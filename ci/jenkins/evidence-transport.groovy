/* Trusted controller helper, not a Jenkinsfile or candidate-defined script.
 * Caller owns authorization, channel, deadline, private staging and key custody.
 * readToString is bounded by the immutable trusted staging precondition, not
 * a defense against a compromised agent or concurrent same-UID mutation.
 */
import hudson.FilePath
import groovy.json.JsonSlurperClassic
import java.nio.file.Files
import java.nio.file.Path
import java.nio.file.StandardOpenOption
import java.nio.file.LinkOption
import java.nio.file.attribute.PosixFilePermissions
import java.security.MessageDigest
import java.util.Base64

class InkEvidenceTransport {
    static final int CHUNK = 1024 * 1024
    static final long CAP = 200L * CHUNK
    static final int PLAN_LIMIT = 64 * 1024

    static void requireThat(boolean condition, String reason) {
        if (!condition) throw new IllegalArgumentException(reason)
    }

    static String hex(byte[] data) {
        return MessageDigest.getInstance('SHA-256').digest(data).encodeHex().toString()
    }

    static boolean integer(Object value) { value instanceof Integer || value instanceof Long }
    static boolean hash(Object value) { value instanceof String && value ==~ /[0-9a-f]{64}/ }

    static String readExact(FilePath file, long size) {
        requireThat(file.isRemote() && !file.isDirectory() && file.length() == size, 'remote file size')
        String value = file.readToString()
        requireThat(value.length() == size && new String(value.getBytes('US-ASCII'), 'US-ASCII') == value, 'remote text size/encoding')
        return value
    }

    static Map plan(String raw) {
        def p = new JsonSlurperClassic().parseText(raw)
        requireThat(p instanceof Map && p.keySet() == ['version','total','sha256','mac','chunks'].toSet(), 'plan fields')
        requireThat(integer(p.version) && p.version == 1 && integer(p.total) && p.total > 0 && p.total <= CAP, 'plan size/version')
        requireThat(hash(p.sha256) && hash(p.mac), 'plan digests')
        requireThat(p.chunks instanceof List && p.chunks.size() == (p.total + CHUNK - 1).intdiv(CHUNK), 'plan count')
        p.chunks.eachWithIndex { row, i ->
            requireThat(row instanceof List && row.size() == 2 && integer(row[0]) &&
                row[0] == Math.min((long)CHUNK, (long)p.total - (long)i * CHUNK) && hash(row[1]), 'plan row')
        }
        return p
    }

    static Map receive(FilePath source, Path parent, Closure guard) {
        guard.call()
        requireThat(source.isRemote() && source.isDirectory(), 'remote directory')
        requireThat(parent.isAbsolute() && parent.toRealPath() == parent && Files.isDirectory(parent, LinkOption.NOFOLLOW_LINKS) &&
            Files.getPosixFilePermissions(parent) == PosixFilePermissions.fromString('rwx------'), 'private controller parent')
        FilePath manifest = source.child('plan.json')
        long length = manifest.length()
        requireThat(length > 0 && length <= PLAN_LIMIT, 'plan length')
        String raw = readExact(manifest, length)
        Map p = plan(raw)
        Path target = Files.createTempDirectory(parent, 'receive-', PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString('rwx------')))
        Path output = target.resolve('envelope.zip')
        Path record = target.resolve('plan.json')
        boolean complete = false
        try {
            Files.createFile(output, PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString('rw-------')))
            def sha = MessageDigest.getInstance('SHA-256')
            long received = 0
            Files.newOutputStream(output, StandardOpenOption.WRITE).withCloseable { stream ->
                p.chunks.eachWithIndex { row, i ->
                    guard.call()
                    int n = row[0]
                    String encoded = readExact(source.child(String.format(java.util.Locale.ROOT, 'chunk-%04d.b64', i)), 4L * (n + 2).intdiv(3))
                    byte[] data = Base64.getDecoder().decode(encoded)
                    requireThat(data.length == n && Base64.getEncoder().encodeToString(data) == encoded && hex(data) == row[1], 'chunk integrity')
                    received += n
                    requireThat(received <= p.total && received <= CAP, 'received bound')
                    stream.write(data); sha.update(data)
                }
            }
            requireThat(received == p.total && Files.size(output) == p.total && sha.digest().encodeHex().toString() == p.sha256, 'whole digest')
            def readback = MessageDigest.getInstance('SHA-256')
            Files.newInputStream(output).withCloseable { stream ->
                byte[] buffer = new byte[65536]; int n
                while ((n = stream.read(buffer)) != -1) readback.update(buffer, 0, n)
            }
            requireThat(readback.digest().encodeHex().toString() == p.sha256, 'readback digest')
            guard.call()
            Files.createFile(record, PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString('rw-------')))
            Files.write(record, raw.getBytes('US-ASCII'), StandardOpenOption.WRITE)
            complete = true
            return [root: target, total: received, sha256: p.sha256, chunks: p.chunks.size()]
        } finally {
            if (!complete) {
                Files.deleteIfExists(record); Files.deleteIfExists(output); Files.deleteIfExists(target)
            }
        }
    }
}
