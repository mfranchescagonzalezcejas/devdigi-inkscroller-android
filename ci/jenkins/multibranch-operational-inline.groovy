/* Template rendered with the reviewed evidence-transport.groovy class by the
 * administrator. Exact rendered script approval only; never load SCM pipeline.
 * Placeholders are fixed reviewed host paths/pins, not build parameters. */
import hudson.FilePath
import groovy.json.JsonSlurperClassic
import java.nio.file.Files
import java.nio.file.Path
import java.nio.file.StandardOpenOption
import java.nio.file.LinkOption
import java.nio.file.attribute.PosixFilePermissions
import java.security.MessageDigest
import java.util.Base64
import com.cloudbees.groovy.cps.NonCPS
import groovy.json.JsonOutput
import java.nio.file.Paths
import java.nio.file.StandardCopyOption
import java.nio.channels.FileChannel
import java.util.concurrent.Callable
import java.util.concurrent.FutureTask
import java.util.concurrent.TimeUnit
import jenkins.model.Jenkins
import jenkins.scm.api.SCMRevisionAction
import io.jenkins.plugins.gitlabbranchsource.MergeRequestSCMRevision
import jenkins.scm.api.mixin.ChangeRequestCheckoutStrategy
import jenkins.scm.api.SCMHeadOrigin

// __TRANSPORT_CLASS__

@NonCPS
Path control(String name) {
    assert name ==~ /MR-[1-9][0-9]{0,8}-[1-9][0-9]{0,8}/
    Path parent=Paths.get('/var/jenkins_home/inkscroller-runtime-v2')
    assert Jenkins.get().getRootDir().toPath().toRealPath()==parent.parent
    assert parent.toRealPath()==parent && Files.isDirectory(parent,LinkOption.NOFOLLOW_LINKS)
    assert Files.getPosixFilePermissions(parent)==PosixFilePermissions.fromString('rwx------')
    return parent.resolve(name)
}

@NonCPS
void publish(Path dir,String field,String text) {
    assert dir.toRealPath()==dir && Files.getPosixFilePermissions(dir)==PosixFilePermissions.fromString('rwx------')
    Path tmp=Files.createTempFile(dir,'.controller-','.tmp',PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString('rw-------')))
    try {
        Files.write(tmp,text.getBytes('UTF-8'),StandardOpenOption.WRITE)
        FileChannel.open(tmp,StandardOpenOption.WRITE).withCloseable { it.force(true) }
        assert !Files.exists(dir.resolve(field),LinkOption.NOFOLLOW_LINKS)
        Files.move(tmp,dir.resolve(field),StandardCopyOption.ATOMIC_MOVE) // one trusted writer
    } finally { Files.deleteIfExists(tmp) }
}

@NonCPS
String readLocal(Path dir,String field,int limit) {
    assert dir.toRealPath()==dir && Files.getPosixFilePermissions(dir)==PosixFilePermissions.fromString('rwx------')
    Path p=dir.resolve(field)
    assert p.toRealPath()==p && Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)
    assert Files.getPosixFilePermissions(p)==PosixFilePermissions.fromString('rw-------')
    assert Files.getAttribute(p,'unix:nlink')==1 && Files.size(p)>0 && Files.size(p)<=limit
    return new String(Files.readAllBytes(p),'UTF-8')
}

@NonCPS
String register(String nodeName,String changeId,String branchName,String buildUrl) {
    def r=currentBuild.rawBuild
    assert nodeName=='victus-android' && changeId==~ /[1-9][0-9]{0,8}/ && branchName=="MR-${changeId}"
    int n=r.getNumber(); assert n>0 && n<=999999999
    String job="DevDigi-InkScroller-CI/GitLab-Multibranch/MR-${changeId}"
    String url="https://jenkins.devdigi.dev/job/DevDigi-InkScroller-CI/job/GitLab-Multibranch/job/MR-${changeId}/${n}/"
    assert r.getParent().getFullName()==job && buildUrl==url && r.isBuilding() && r.getQueueId()>0
    // Indexing is a wake-up signal, not an immutable revision of this run.
    assert r.getCauses().size()==1 && r.getCauses()[0] instanceof jenkins.branch.BranchIndexingCause
    def jobObject=r.getParent(); def folder=jobObject.getParent()
    assert folder.getFullName()=='DevDigi-InkScroller-CI/GitLab-Multibranch' && !folder.isDisabled()
    def branch=jobObject.getProperty(org.jenkinsci.plugins.workflow.multibranch.BranchJobProperty.class).getBranch()
    assert branch.getSourceId()=='inkscroller-d4e-source' && branch.getHead().getName()==branchName
    def scmSource=folder.getSCMSource(branch.getSourceId())
    assert scmSource!=null && scmSource.getProjectId()==90401187L && scmSource.getCredentialsId()=='inkscroller-d4e-discovery'
    assert r.getActions(SCMRevisionAction).isEmpty() : 'Unexpected existing revision action; no dispatch'
    def revision=bounded(45) {
        def originalAuth=Jenkins.getAuthentication2()
        def context=hudson.security.ACL.as2(hudson.security.ACL.SYSTEM2)
        def selectedRevision
        try {
            assert Jenkins.getAuthentication2()==hudson.security.ACL.SYSTEM2
            selectedRevision=scmSource.fetch(branch.getHead(),hudson.model.TaskListener.NULL)
        } finally {
            context.close()
        }
        assert Jenkins.getAuthentication2()==originalAuth
        return selectedRevision
    }
    assert revision instanceof MergeRequestSCMRevision : 'Exact build-start SCM revision unavailable; no dispatch'
    def head=revision.getHead(); assert head.getId()==changeId
    assert head.getName()==branchName && head.getTarget().getName()=='develop' && head.getOrigin() instanceof SCMHeadOrigin.Default && head.getCheckoutStrategy()==ChangeRequestCheckoutStrategy.HEAD
    String source=revision.getHeadHash(); String target=revision.getBaseHash()
    assert source==~ /[0-9a-f]{40}/ && target==~ /[0-9a-f]{40}/ && source!=target
    r.addAction(new SCMRevisionAction(scmSource,revision)); r.save()
    def saved=r.getActions(SCMRevisionAction)
    assert saved.size()==1 && saved[0].getSourceId()==scmSource.getId() && saved[0].getRevision().getHeadHash()==source && saved[0].getRevision().getBaseHash()==target
    String name="MR-${changeId}-${n}"
    assert !Files.exists(control(name).parent.resolveSibling('inkscroller-runtime-v2-archive').resolve(name),LinkOption.NOFOLLOW_LINKS)
    Path p=control(name); Files.createDirectory(p,PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString('rwx------')))
    publish(p,'request.json',JsonOutput.toJson([iid:Integer.parseInt(changeId),build:n,job:job,url:url,queue_id:r.getQueueId(),timestamp:r.getTimeInMillis(),agent:nodeName,selected_source:source,selected_target:target])+'\n')
    return name
}

@NonCPS
boolean ready(String name,String field) {
    Path p=control(name)
    if (Files.exists(p.resolve('blocked'),LinkOption.NOFOLLOW_LINKS)) throw new IllegalStateException('Trusted host blocked this attempt')
    return Files.isRegularFile(p.resolve(field),LinkOption.NOFOLLOW_LINKS)
}

@NonCPS
Object bounded(int seconds,Closure work) {
    FutureTask task=new FutureTask(work as Callable)
    Thread thread=new Thread(task,'inkscroller-bounded-rpc'); thread.setDaemon(true); thread.start()
    try { return task.get(seconds,TimeUnit.SECONDS) }
    finally { if (!task.isDone()) task.cancel(true) }
}

@NonCPS
FilePath remoteRoot(String name,boolean create) {
    def c=Jenkins.get().getComputer('victus-android'); assert c!=null && c.isOnline() && c.getChannel()!=null
    FilePath p=new FilePath(c.getChannel(),'__AGENT_RUNTIME__').child(name)
    if (create) { assert !p.exists(); p.mkdirs(); p.chmod(0700) }
    else assert p.isDirectory()
    return p
}

@NonCPS
void deliverDispatch(String name) {
    String raw=readLocal(control(name),'dispatch.json',1024*1024)
    bounded(30) {
        FilePath p=remoteRoot(name,true).child('dispatch.json'); assert !p.exists()
        p.write(raw,'UTF-8'); p.chmod(0600); return null
    }
}

@NonCPS
String notifyReady(String name) {
    String raw=bounded(30) {
        FilePath p=remoteRoot(name,false).child('result-ready.json'); long n=p.length()
        assert n>0 && n<=4096; return InkEvidenceTransport.readExact(p,n)
    }
    def data=new JsonSlurperClassic().parseText(raw)
    assert data.keySet()==['kind'].toSet() && data.kind in ['pass','android_jvm']
    publish(control(name),'result-ready.json',raw); return data.kind
}

@NonCPS
void deliverKey(String name) {
    // Never return the key into CPS/pipeline state, shell arguments or logs.
    Path root=control(name); Path key=root.resolve('key.b64')
    String raw=readLocal(root,'key.b64',44)
    try {
        if (raw.length()!=44 || Base64.getDecoder().decode(raw).length!=32) throw new IllegalStateException('Invalid ephemeral key shape')
        bounded(30) {
            FilePath p=remoteRoot(name,false).child('key.b64'); assert !p.exists()
            p.write(raw,'US-ASCII'); p.chmod(0600); return null
        }
    } catch (Exception ignored) { throw new IllegalStateException('Ephemeral key delivery failed') }
    finally { Files.deleteIfExists(key) }
}

@NonCPS
void receiveStage(String name) {
    Path p=control(name)
    bounded(150) {
        FilePath source=remoteRoot(name,false).child('stage'); def channel=source.getChannel()
        long deadline=System.nanoTime()+TimeUnit.SECONDS.toNanos(145)
        Closure guard={
            assert !Thread.currentThread().isInterrupted() && System.nanoTime()<deadline
            def c=Jenkins.get().getComputer('victus-android'); assert c!=null && c.isOnline() && c.getChannel()==channel
        }
        def result=InkEvidenceTransport.receive(source,p,guard); guard.call()
        assert !Files.exists(p.resolve('received'),LinkOption.NOFOLLOW_LINKS)
        Files.move(result.root,p.resolve('received'),StandardCopyOption.ATOMIC_MOVE); return null
    }
}

@NonCPS
void checkIntake(String name,String kind) {
    def d=new JsonSlurperClassic().parseText(readLocal(control(name),'intake.ok',4096))
    assert d==[kind:kind]
}

@NonCPS
void retire(String name) {
    try { Files.deleteIfExists(control(name).resolve('key.b64')) } finally {
        bounded(30) {
            def c=Jenkins.get().getComputer('victus-android'); assert c!=null && c.isOnline() && c.getChannel()!=null
            FilePath root=new FilePath(c.getChannel(),'__AGENT_RUNTIME__').child(name)
            if (root.exists()) { assert root.isDirectory(); FilePath p=root.child('key.b64'); if (p.exists()) { assert !p.isDirectory(); p.delete(); assert !p.exists() } }
            return null
        }
    }
}

// No checkout, credentials binding, release stages or status steps from SCM.
node('victus-android') {
    timeout(time:45,unit:'MINUTES') {
        String name=null
        try {
            name=register(env.NODE_NAME,env.CHANGE_ID,env.BRANCH_NAME,env.BUILD_URL)
            waitUntil(initialRecurrencePeriod:3000) { ready(name,'dispatch.json') }
            deliverDispatch(name)
            withEnv(["INK_RUN=__AGENT_RUNTIME__/${name}",'INK_DEPLOY=__DEPLOY__','INK_DEPLOY_PIN=__PIN__','INK_CONFIG=__CONFIG__','INK_CONFIG_PIN=__CONFIG_PIN__']) {
                String wrapper='''#!/usr/bin/bash
set -euo pipefail
set +x
umask 077
[[ "$(sha256sum "$INK_DEPLOY/SHA256SUMS" | cut -d ' ' -f1)" == "$INK_DEPLOY_PIN" ]]
[[ "$(sha256sum "$INK_CONFIG" | cut -d ' ' -f1)" == "$INK_CONFIG_PIN" ]]
(cd "$INK_DEPLOY"; sha256sum --check --strict SHA256SUMS >/dev/null)
exec /usr/bin/python3 -B -E -s "$INK_DEPLOY/ci/jenkins/live_agent.py" "$INK_PHASE" --root "$INK_RUN" --config "$INK_CONFIG" --config-pin "$INK_CONFIG_PIN" --deployment-pin "$INK_DEPLOY_PIN"
'''
                withEnv(['INK_PHASE=run']) { sh(label:'Trusted offline candidate runner',script:wrapper) }
                String kind=notifyReady(name)
                waitUntil(initialRecurrencePeriod:3000) { ready(name,'key.b64') }
                deliverKey(name)
                withEnv(['INK_PHASE=stage']) { sh(label:'Seal retained evidence',script:wrapper) }
                receiveStage(name)
                waitUntil(initialRecurrencePeriod:3000) { ready(name,'intake.ok') }
                checkIntake(name,kind)
                if (kind=='android_jvm') error('Verified Android JVM failure')
                echo('TRUSTED_INTAKE_PASS; terminal status requires independent completed-build observer')
            }
        } finally { if (name!=null) retire(name) }
    }
}
