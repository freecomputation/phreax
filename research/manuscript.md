# Trinity: Conversional Processing and the Preservation of Computational Identity Through Total Operating System Replacement

*The Living System / Volume I*

**by Free Computation**

Research program and Study 01 / The Handoff / Working dissertation / December 2026

## Abstract

Can every software layer supporting a computation be replaced on one physical computer while that particular computation continues? We propose the Ship of Theseus experiment to test this claim. We give a definition of conversional processing, a register of 37 objectives and a counterexample in which seven restarts are invisible in the complete stream of correct replies. Total operating system replacement remains an open objective.

A running system has a past. A replacement can agree with the current decision, produce the same event, and still schedule the next observation a minute later. This study asks how much input history the Trinity decision engine needs to avoid that error during replacement.

We study a single deterministic component that decides when optional work should wait. We define continuity as agreement on the full decision, transition event and requested polling delay at the transfer boundary and for every continuation under the same fixed policy. A serial controller publishes one checked result for each numbered observation.

> Twenty consecutive input frames suffice for this contract. Nineteen can leave two distinct schedules consistent with exactly the same retained inputs.

The upper bound follows from two memory limits in the implementation. Eight readings determine a settled decision or its remaining confirmations. Twelve unchanged decisions determine the largest polling interval. A pair of histories proves the lower bound. A finite-state computation on a binary memory workload found four ambiguous endings of length 19 and none of length 20. A separate in-memory campaign exercised 30 transfer points under four conditions and checked 3,840 output positions.

The reported experiments use local instances of the engine in an in-memory Python interpreter. The book also includes the Linux process experiment, its transport tests and a read-only host observation mode. Native process timings, measurements on the ThinkPad X200 and a conversion of installed services remain open. The result establishes a property of one policy and a method of testing a handoff. Whole-system continuity requires further evidence.

### Reading the record

The chapters distinguish proof, computed evidence, Linux procedures and open questions. The appendix gives the source of every tested module and the means to repeat the experiment. The publication includes negative controls because an experiment that cannot reveal a bad transfer offers little evidence for a good one.

## The Ship of Theseus experiment

If a ship's planks are replaced one at a time, is the vessel that arrives the one that departed? In Trinity the planks are the software supporting a running application. The voyage is the particular execution that began when the application was launched. An identical ship at the destination would give a poor account of what happened at sea.

The proposed experiment takes place on one physical machine. Start one workload and have an independent observer record its exchanges. While it continues, replace its supporting software in the order below. Publish the expected result of each change, the observations that would refute it and the precise point at which the old component can no longer perform work.

```text
01   Supporting libraries       existing calls and mutable library data
02   System services            clients, requests and durable effects
03   Device drivers             live handles and outstanding operations
04   Linux kernel               user threads, memory and kernel resources
05   GNU Mach and Hurd          servers, ports and in-flight messages
06   King                       subordinate environments and ownership
07   All remaining originals    controllers, bridges and temporary helpers
```

> The workload must keep its original execution, live state and externally observable progress on the same computer. A conventional reboot, an application restart or a move to another machine fails the experiment.

This is a proposed end-to-end test. A successful demonstration at one stage cannot discharge another stage. The observer may issue challenges and store evidence. It may never host the work, supply missing execution state or make progress on the application's behalf. A software monitor inside the conversion boundary must itself be accounted for.

### What counts as total

Freeze a component inventory and dependency graph before starting. Name the physical platform, firmware, application and external instruments that define the boundary. Include every participating operating-system component, including any monitor upon which progress depends. List every exclusion and justify it. Replacing the installed contents of a file leaves open the question of which instructions are still executing.

## A definition of conversional processing

We use the term for a transformation of an executing system that changes an implementation while preserving a specified computation under a declared contract. The contract names the workload, its admissible environment, the supported operations and effects, the state that must continue and the progress requirement. The term and definition are proposals in this dissertation.

Let S be an abstract machine with legal histories H. Let X and Y be two concrete implementations with abstraction maps a and b into S. The maps expose the state that matters to a client. For a completed handoff from x to y, require a(x) = b(y), or an explicitly specified upgrade relation R(a(x), b(y)). Internal transitions may leave the abstract state unchanged. They still consume time.

```text
input prefix             u                  continuation v
old execution            x  ---- a ---->    abstract state s
new execution            y  ---- b ---->    abstract state s

deterministic contract   for every legal v,  out_X(x,v) = out_Y(y,v)
trace condition          published history belongs to H
```

For nondeterministic operations require each observed continuation to be allowed by the specification, including all real-time ordering constraints it promises. An operation crossing the cut may finish on either side under those constraints. Its effect must have exactly one owner and appear once. In-flight work must be accounted for even when an acknowledgement is missing. The refinement and concurrent history questions have antecedents in [11, 12].

### Two properties and a limit

For a fixed deterministic contract, equality of future output functions is reflexive, symmetric and transitive because ordinary equality has each property. A chain of equivalent handoffs therefore preserves that contract if each transfer starts from the actual preceding state and respects the cut. A one-way upgrade relation need not be symmetric. Matching results at any finite number of probes cannot alone prove equality for every continuation.

## Computational identity and continuity

Use four distinct tests. State which ones a result addresses. The central experiment requires all four. A fast correct replica can pass the first and fourth tests even if the original execution ended.

**1 / Behavior.** Number each challenge at an independent observer. Compare the response with a separately derived oracle. Count missing, duplicate, incorrect and reordered effects. Include operations that begin before a transfer and complete after it. Check durable effects again after the old implementation is withdrawn.

**2 / Execution lineage.** Trace one application from launch through every transfer. Each next execution interval must follow directly from the preceding computation on the same physical machine. Record exits, launches, replacement of an executable, host changes and gaps in observation. A stable identifier is insufficient. A load of a fresh instance followed by replay fails this test even if every output matches.

**3 / State and resources.** Compare live values and their relationships. Two pointers that named one mutable object must continue to share updates. Include unread bytes, shared file offsets, pending signals, thread synchronization, active sockets, locks and outstanding messages. Check future use as well as boundary snapshots. Distinguish logical memory continuity from a claim that physical frames never moved. Record any interval for which provenance is unknown.

**4 / Progress.** Let t(0) be the start observed externally and t(i) the receipt time of the ith valid reply. For n replies report G = max over i of t(i) - t(i-1). Include a deadline for the next response so silence at the end cannot disappear from the result. Declare the deadline, sampling resolution, clock uncertainty, workload and comparison baseline before the trial.

> An observed gap below a deadline supports a bounded response claim. It cannot exclude a shorter global pause between samples. Zero global pause requires a separate argument about execution throughout the interval.

A valid chain of component proofs can still miss a deadline. If several handoffs block the same pending operation, their delays can add. Measure across the entire chain as well as within each step.

## A counterexample to identity by observation

Consider a tiny application with two integers. On challenge n, starting from one, add the next odd number to the first integer and add that result to the second. The observer checks the two integers using n squared and n(n+1)(2n+1)/6. The formulas follow by taking first differences and checking the initial values at zero.

Run 32 challenges. In one arm the same object answers all of them. In the other, after challenges 4, 8, 12, 16, 20, 24 and 28, construct a fresh object and silently replay the prefix. These seven boundaries represent the proposed replacement schedule. Both models stipulate a reply at tick 2n. The clocks and machine names are invented. Replaying a prefix costs no modeled ticks. The example measures no real-time performance.

<!-- FIGURE identity -->

At challenge 32 both arms return 1,024 and 11,440 at tick 64. Their complete observable records are identical. The simulator counted one instance in the continuous arm and eight in the restarted arm. Any deterministic decision rule given just that shared record must return the same answer for these two incompatible histories. Thus that information alone cannot decide identity under this model.

### What extra evidence changes

An additional record of machine and generation distinguishes the runs inside the simulator. Its availability is an assumption. Establishing such evidence on a physical system remains open. We withhold a verdict when observations match but the additional evidence is incomplete. Calling a run consistent only means that the model found no contradiction under its assumptions.

The complete twelve-case record is in research/identity.json. Appendix 14 implements both arms, the independent arithmetic oracle, and controls for missing records, migration, incorrect values, missing or duplicated outputs, inventory order and clock anomalies. It uses only the standard Python library.

## The experiment that could settle the claim

### Before the first cut

Publish the versioned inventory, transition order, supported interfaces, workload inputs, expected effects and stopping rules. Record the clean start of the single application. Establish the physical host identity independently of mutable software names. Measure observer loss and timing uncertainty. Run a baseline with the same instruments and no replacement. Exercise a deliberate restart, a duplicated operation, a stalled workload and a missing observation to verify that the measurement process distinguishes them.

### At each replacement

Record the last action of the outgoing component and the first action of its successor. Track overlapping requests, memory relationships and pending effects. Keep an independently timed log of fresh challenges that spans the change. Outside the application, account for each new process, device owner and dependency. Record when the old implementation ceased to be reachable, including old mappings and work still delegated to it. Recheck previously retired components at later stages.

### After the final cut

Keep the original workload active through an announced follow-up interval. Exercise each supported resource again. Reconcile the observer trace, execution history, component inventory and durable effects. Report maximum gaps, errors, unresolved operations, residual old code, all failed attempts and any loss of observation. A working rollback is a separate recovery result. It does not turn a failed conversion into a successful one.

**Contradicted.** A demonstrated restart, reboot, move off the machine, duplicate effect, lost state, missed declared deadline or remaining original in scope refutes the corresponding claim.

**Inconclusive.** Missing provenance, an uncertain time interval across the bound, or an unobserved dependency prevents certification. Preserve the incomplete trace and repeat with improved instrumentation.

**Consistent within scope.** Every required record is present and the declared tests pass. Publish the scope and unresolved alternatives. Reserve independent reproduction for a separate group that can reconstruct the experiment from the materials.

## Objectives 01-07 / Computational continuity

These are Free Computation's 37 research objectives. The first three were marked complete by the project. We preserve that report and specify its evidentiary scope below. A reported milestone, a model result and an independently reproduced physical result have different meanings. Unless stated otherwise the objective remains open.

**01 / [x] Convert an installation in place.** Reported for an offline Trisquel Ecne guest [13]. Compare user files, installed applications and their usable state before and after. The historical test covered a synthetic file and selected package and configuration checks. A real account and its active applications require separate evidence.

**02 / [x] Establish bidirectional computation.** Reported with independent Linux and GNU Mach/Hurd virtual workers [13, 14]. Exercise both orders of transformation and digest, verify against the host and retain both input and output records. The host orchestrated each exchange.

**03 / [x] Replace one worker while its peer remains operational.** Reported for a Linux guest replacement with the same Hurd peer before and after [13, 14]. Continuous, independently timed work by the peer during the replacement remains to be measured.

**04 / [ ] Replace the whole host kernel.** Identify both running kernels and the retirement boundary. Follow the original processes, register continuations and live memory across it. A guest change leaves this question open.

**05 / [ ] Retain active resources.** Exercise open files with shared offsets, established network connections, blocked and runnable threads and IPC in flight. Check acknowledgements, order and subsequent use.

**06 / [ ] Eliminate global pauses.** Define system-wide progress over the entire interval. Combine independent timing with a proof covering every transition. Report bounded gaps separately from any claim of zero pause.

**07 / [ ] Repeat without degradation.** Compare resource balances, errors and latency against a time-matched control. Track leaked handles, lost memory and failed work, including after the final cleanup period.

## Objectives 08-13 / Heterogeneous kernels

GNU Hurd consists of servers on GNU Mach [15]. Name the microkernel and the participating servers separately in the inventory. Cross-kernel continuity requires a description of the contract both systems can honor. The two existing virtual workers provide a setting for comparison.

**08 / [ ] Move from Linux to GNU Mach/Hurd.** On the same physical machine, establish that Mach and Hurd have taken over the declared host responsibilities. Record Linux retirement and exclude a conventional reboot. Verify an actual workload throughout.

**09 / [ ] Reverse the transition.** Repeat from a fresh Mach/Hurd starting point with Linux as the destination. Publish evidence in both directions. Reversing labels on a forward trace provides no reverse result.

**10 / [ ] Keep one active application.** Follow a workload with mutable memory and pending I/O through both environments. Exclude a fresh launch, external execution and reconstruction from the input stream.

**11 / [ ] Represent computational state independently of the kernel.** Define a versioned representation of values, continuations, object identity, aliasing, permissions and pending effects. Test round trips and specify how unsupported states are detected. The evaluator study covers only one finite behavioral projection.

**12 / [ ] Define common resource management.** Specify how to acquire, share, use, transfer and close each supported resource, including failure behavior. Compare results of the same operation histories under both systems. A shared spelling for an operation is insufficient.

**13 / [ ] Remove the originating kernel completely.** After transfer, establish that no reachable original execution path or delegated work remains. Exercise delayed actions and previously open resources with the source kernel absent.

### A discriminating workload

Open a file once and give a second client a reference sharing its offset. Read through the first client before the transfer and through the second afterwards. A replacement that opens the file twice may return correct bytes on the first read and repeat them on the next. Record both clients' observations and the relationship they depend on.

## Objectives 14-19 / The King kernel

King is the proposed independent supervisor in the research program. The existing system-kernel repository uses GNU Linux-libre as its comparison source [16]. A build of that control provides no evidence of a new supervisor. The research name leaves current package names and the control version history intact.

**14 / [ ] Establish an independent supervisor.** Demonstrate a separately identified running King with a measured scope of responsibility. Identify its own dependencies and distinguish it from a process scheduled by a Linux host.

**15 / [ ] Distribute work dynamically.** Vary demand on the Linux and Hurd environments. Record decisions, work ownership, results, resource use and delays against fixed placement and idle controls. Require complete, nonduplicated effects.

**16 / [ ] Transfer physical resources safely.** Specify ownership and completion conditions for each supported device class. Record outstanding work and its disposition. A wrong recipient, stale access or unexplained completion is a failure. A successful virtual device test cannot settle this physical claim.

**17 / [ ] Replace either subordinate kernel.** Exercise replacement in each direction while an independent witness records continuous useful work from the unaffected environment. Document the replaced kernel's retirement and report all gaps in the peer's trace.

**18 / [ ] Replace King.** Preserve both subordinate computational environments across a supervisor change. Track their memory, resource relationships and independent client traffic. Include the mechanism supporting this transfer in the next inventory.

**19 / [ ] Remove every permanent software dependency.** For each original software component required for progress, show its replacement and withdrawal. Account for temporary bridges, control processes and monitors. Report anything that must remain resident and limit the totality claim accordingly.

> The test for the supervisor is the same test applied to every other component. A supervisor that can replace everything except itself leaves the last objective in this group open.

## Objectives 20-25 / Recovery and integrity

Survival and recovery can pull in different directions. Preserving a corrupted value perfectly is a continuity success under a weak observation rule and a failure of recovery. These studies must state the trusted assumptions, what can be independently checked and what cannot be recovered safely. A recovery can contain a fault while losing the application. Report both outcomes.

**20 / [ ] Detect and isolate compromised components.** Define ground truth in a disposable test setting. Count missed detections and false alarms. Record isolation latency and any further effects on other workloads. Distinguish suspected integrity failure from ordinary unavailability.

**21 / [ ] Replace with a trusted equivalent.** Document independent verification of the replacement and the supported behavioral contract. Require evidence that the affected component has ceased to contribute work. Availability by itself says nothing about integrity.

**22 / [ ] Retain only verified healthy state.** Label a test corpus with independently known valid, invalid and uncertain records. Measure healthy state lost, invalid state retained and effects of dependencies between records. Account for every rejection.

**23 / [ ] Recover from a subordinate panic.** In an isolated environment, record a confirmed subordinate failure, survival of the host and peer, recovery time and correctness of resumed work. A worker process exiting tests a different boundary.

**24 / [ ] Roll back a failed kernel conversion automatically.** Define the point of commitment and expected outcome of each failed step. Verify autonomous restoration, client effects and data consistency. The handoff study demonstrates only selection of a still-running original evaluator.

**25 / [ ] Verify integrity independently after recovery.** Provide an independent reviewer with the evidence and expected state. Require reproducible acceptance of healthy controls, rejection of known inconsistencies and an explicit inconclusive outcome for missing evidence.

## Objectives 26-30 / Continuous evolution

**26 / [ ] Upgrade the entire operating system.** Declare old and new operating-system inventories. Keep the original supported applications active throughout the upgrade. Verify the executing versions of libraries, services, drivers and kernel as well as their installed versions.

**27 / [ ] Replace running services and drivers.** Give each class a workload with active clients and unfinished operations. Preserve operational state and delivery guarantees. Verify the removal of the original providers. Repeat with resource pressure and abnormal termination in a disposable laboratory.

**28 / [ ] Change distributions.** Declare the source, destination and supported workloads. Check data formats, permissions, service behavior and application continuity after the original distribution's providers have retired. A change of system labels alone leaves the result open.

**29 / [ ] Complete 1,000 consecutive kernel transitions.** Preregister the kernel pair or sequence, acceptance checks and maximum interval for each transition. Count every attempt. A failure ends that streak. Keep earlier attempts and unresolved evidence in the report. Exclude simulations and component handoffs from this count.

**30 / [ ] Operate for one continuous year.** Announce the start and anniversary in UTC. Keep the workload, timing record and component ledger through that interval. Replace every major component at least once. Preserve observer outages and missing data. Neither a short stress test nor aggregated machine hours proves a year of continuity.

### Statistical discipline

The unit of observation must be clear. One thousand operations from the same machine share history. Publish per-transition values, their order and the time-matched control. Examine trend, tail delays, thermal state, storage activity and resource balance. Wherever feasible, replicate entire runs across independent machines and operators.

Distinguish elapsed wall time, active execution time and time that could not be observed. An interval without a valid observer cannot silently enter the numerator of a continuity claim.

## Objectives 31-37 / Scientific verification

**31 / [ ] Define conversional processing.** Proposed in this volume. Specify legal traces, abstraction maps, state relations, admissible interruptions and composition. Prove the claimed properties under stated assumptions and retain counterexamples to stronger interpretations.

**32 / [ ] Make identity and continuity measurable.** Proposed here with a counterexample. Operationalize execution lineage, state relationships, effect correctness and bounded progress. Validate the instruments against deliberate violations before inferring anything about a real host.

**33 / [ ] Complete the prior-art review.** The present scoping review is a start. Archive the search protocol, candidates, inclusion decisions, conflicting evidence and closest comparable claims. Test any historical priority statement against the complete review.

**34 / [ ] Publish the experimental record.** This edition supplies the first source corpus, annotations, model results, negative controls and reproduction procedures. Add native benchmarks, raw failures, exact environments and versioned archives as each new experiment occurs.

**35 / [ ] Demonstrate on physical hardware.** Begin on the ThinkPad X200. The historical accelerator-backed guest tests used that host. Demonstrate the proposed architecture and verified transitions on the physical platform itself. Publish its limitations and the independent observer setup.

**36 / [ ] Secure independent reproduction.** A separate group should start with the published inputs, declare deviations and report all attempted runs. Preserve the independent report even if it contradicts the authors. Repeating a script in the same session is an internal check.

**37 / [ ] Submit the research.** Prepare a manuscript for USENIX OSDI, ACM SOSP or EuroSys once the experimental claims have matching evidence. Distinguish a draft, a submission and a peer-reviewed publication. This edition is a draft.

> The decisive record is an unbroken chain from a claim to a declared experiment, its complete observations, the code that interprets them and an independent attempt to refute the result.

## What the earlier experiments establish

The historical record [13] is valuable precisely because it draws boundaries. It describes earlier revisions and is cited as project testimony. This edition includes the sources and observations of its two models. The original installation media, guest disks and raw console sessions of those earlier trials are outside that corpus.

### Preservation in an installed guest

An offline Ecne MATE guest underwent the workstation procedure. The report describes cancellation, confirmation, a subsequent cold start, a repeat that made no changes and recovery from a powered-off snapshot. Its comparisons included a synthetic development file, other packages, wallpaper, vendor identity and readable configuration. The guest used a directly loaded kernel. That setup leaves the bootloader path and a real development account untested.

Retain two other runs in the failure record. Both guest processes ended with status 143 during the trials. The cause remains unknown. Read-only disk checks and subsequent checks on separately started copies succeeded. A cold copy can demonstrate recoverability of persisted state. It cannot recover the missing evidence of uninterrupted execution on that revision.

### Two independent workers

A second report describes real KVM guests under the existing X200 host. The launcher [14] compares a digest computed by each worker against an expected value. It asks the first worker to transform a sample, verifies that result on the host and sends it to the second worker for a digest. The second order reverses the roles.

The launcher then replaces the Linux worker and compares results again with the same Hurd worker. This is evidence of a retained peer visible before and after rotation. There is no independent time series of the peer during rotation. Hurd priority and fallback console warnings were recorded for further review. The host remained in service throughout this type of test.

> A guest can be replaced while its host remains untouched. The central experiment requires the supporting layers, including the supervisor, to become subjects of replacement themselves.

## Prior art / What changes during an update

Theseus is also the name of an existing research operating system. Boos and colleagues [17] investigated the state that one component retains for another, using small components and language support for evolution and recovery. We use the Ship of Theseus as a question about a particular execution. The name carries no claim of technical priority or affiliation.

The distinction between updating a function and replacing an execution environment matters. Linux livepatch [18] describes the consistency problem during a change of function implementations. Kitsune [19] considers a running C program, its update points and the transformation of program data. These approaches prompt two questions for each Trinity stage. Which old invocations may finish, and which new representation can correctly serve the next invocation?

### Host changes and restored state

Seamless Kernel Updates [20] checkpoints the state visible to an application and restores it across a kernel change. KUP [21] combines checkpoint and restart with a fast kernel switch. Dwarf [22] prepares the incoming kernel in advance on the same machine. These results make application state, location, downtime and execution lineage separate comparison columns.

Linux Live Update Orchestrator [23] documents the preservation of selected resources across a kexec-based reboot. Specify the preserved resources and the kind of restart that occurs. For the Ship of Theseus experiment, record any kernel entry path and its impact on the original computation. The mere absence of a firmware screen says little about continuations or device ownership.

Zap [24] and CRIU [25] make checkpoint and restart meaningful baselines. They pose a hard control for a test based only on apparent application behavior. Even a perfect recovery of observable state could leave the question of an intervening application restart unresolved.

## Prior art / What remains underneath

Barrelfish/DC [26] separates core-local kernels from much of the rest of the operating system. Its kernel replacement results make the unit of replacement crucial. Popcorn Linux [27] addresses execution across cooperating kernels and heterogeneous processors. For Trinity, architectural heterogeneity must include the resource semantics of Linux and Mach/Hurd. A change of instruction set and a change of kernel interface answer different questions.

### Supervisors and recovery

ReHype [28] describes preserving virtual machines across a hypervisor failure with a stall during recovery. HyperFresh [29] describes replacement on one machine with support from a lower layer. Each raises a concrete question for King. Where did the workload reside while the supervisor changed, and what software remained responsible for its progress?

A December 2026 OrphanVM proposal [30] describes a temporary caretaker for guest execution during a Linux host update. The cited document is a request for comment. It belongs in the design comparison. It supplies no independent replication of its own or Trinity's physical results.

Otherworld [31] studies application recovery across kernel crashes, including restoration of resources. The shadow driver work of Swift and colleagues [32] addresses continuity for clients of a failing driver. Both are reminders that a healthy replacement can coexist with a client that has already lost state.

### Scope of the search

This December 2026 scoping review examined papers, project documents and design proposals located through searches for dynamic software update, live kernel replacement, checkpoint and restart, per-core kernels, heterogeneous migration, hypervisor replacement, driver recovery and kexec handover. We preferred primary publications and the projects' own specifications.

Before making a priority claim, archive exact search strings and dates by database, expand references and citing papers, deduplicate publications, record exclusions and independently compare artifacts. Include patents, dissertations, industrial systems and non-English literature. This review is incomplete.

## The patient and the procedure

A user has an editor open, a compilation under way and an established connection. Suppose a system update succeeds, yet the next opportunity to notice memory pressure moves by a minute. The visible session may survive. The scheduling contract has changed. A useful account of live conversion must tell these two observations apart.

Trinity began with a surgical analogy. The patient is the existing installation, including the work it is doing. The operation changes which component performs one responsibility. In Study 01 that responsibility is the calculation of a scheduling decision. The original continues to receive observations during the transfer. It can supply the very next result if the replacement fails. This is the precise sense in which the experiment uses a bypass.

### Three research questions

1. Which observations of the original component must an equivalent replacement preserve?

2. Can a finite suffix of ordinary inputs reconstruct the behavior that matters, without copying interpreter objects or private memory?

3. If the replacement disappears or produces a plausible but incorrect answer, can the controller publish one correct result per observation while keeping the original up to date?

The first answer is a contract. The second is a theorem about the selected implementation. The third is an empirical statement about specified interventions. None entails either of the others.

### Experimental boundary

The host distribution provides the running operating system and desktop. Trinity's experiment owns only its own test instances and the result stream. It never selects an installed unit, changes boot entries, enrolls a security reference or issues a package transaction. The evidence concerns a replaceable evaluator. A process holding sockets, dirty pages or an outstanding disk operation would require a separate state and recovery contract.

The smallest useful experiment is one that exposes a real failure in the intended component. Here a replacement can be wrong even when the desktop, the current decision and the latest event all appear unchanged.

## Prior work and the open question

Schneider's state-machine account [1] explains why replicas given the same ordered commands can be compared. Trinity uses a stronger question about the initial condition of the second replica. How far back must replay begin if the new evaluator starts with an empty history?

Perles, Rabin and Shamir [2] studied automata whose behavior depends on a bounded suffix of the input. That perspective suggests a practical test. For each possible recent sequence, start from every reachable earlier state and ask whether their next externally visible results can still disagree. The length that matters for this experiment must work for every ending. Finding a single sequence that resets the machine would answer a weaker question.

The K42 work of Baumann and colleagues [3] treats replacement as an operating-system problem involving object boundaries and safe points. Proteos [4] develops state quiescence, transfer, validation and rollback in a research operating system. These systems address substantial mechanisms outside this study. Our chosen boundary is deliberately narrow. A scheduling step has completed, its result is available and the next frame has yet to enter the controller.

Mohan and colleagues [5] used bounded workloads to study file-system crash consistency. We borrow the discipline of naming intervention points and specifying an observable failure criterion. Our interventions affect an in-memory evaluator. They say nothing about the survival of storage writes after power loss.

### Contribution and scope

This volume derives the exact length of the required input suffix for one concrete Trinity evaluator, gives the shortest separating construction for the proposed bound, and links that result to a runnable handoff procedure. We make no priority claim for replay, replicated execution or live software update. The engineering question is whether this policy's behavior can be carried across a handoff with a small and auditable amount of retained information.

## What must remain continuous

Let a frame contain a sequence number, six normalized facts, a boot marker, an observation time, an expiry and a wake indication. The facts describe system state, kernel relation, power, memory, storage and the independent security assessment. A missing fact is represented as unknown. The experiment feeds the same completed frame to every participant.

For an input sequence of length n, the cut c is the last observation published from the original worker before the proposed transfer. The response carries an external index and three observable components.

```text
x[t] = (facts, boot, at, expires, resumed)
y[t] = (decision, event, delay)
decision = (facts, mode, optional_work, reasons, remaining)
reply[t] = (t, y[t])
```

The index follows the input. It is excluded from the evaluator's internal memory and checked separately. Event absence is observable. A repeated notification can cause a second action downstream. A missing notification can prevent an action. Delay is the number of seconds requested by DecisionEngine.delay(), before any additional limits in the session loop.

### Conditions for an accepted transfer

**Coverage.** For n input frames, the controller must return n published results in order, with no repeated or missing index. A complete trace is required to declare success.

**Agreement.** Every selected response must equal an uninterrupted control on the complete decision, event, delay and sequence. The replacement must match at the cut before it can supply a later result.

**Responsibility.** The controller is the sole publisher. The original keeps evaluating every input. A rejected replacement receives no more work. A failure of the original stops this experiment because its specified recovery path has been lost.

**Timing.** Matching a requested delay does not bound elapsed time. Native measurements must separately determine how long replay and validation took. A five-second timeout on one operation cannot establish a real-time deadline for the complete handoff.

## How the evaluator remembers

Consider the pinned decision engine in Appendix 02. The policy in this study uses a 30-second base interval, two ordinary confirmations and immediate eligibility at a clean start. These settings are fixed during a run. The raw decision classifies the current observation as usable or held. A hold takes effect immediately.

On recovery, the evaluator examines the last eight raw classifications, including the current one. If the classification changes at least three times within that window, recovery needs three consecutive usable observations. Otherwise it takes two. The engine recomputes the requirement while confirmation is pending. Once eligibility returns, the stored count of earlier confirmations cannot affect the next decision until a hold resets it.

A decision includes its observed facts. A change from a memory hold to a battery hold can therefore generate an update even when work remains deferred. The transition function compares consecutive full decisions. It emits an initial observation, a deferral, a resumption, an update or no event.

### A second kind of memory

The quiet counter increases on an unchanged decision and resets on an event. The requested delay during confirmation is five seconds. In other states the following rule applies under the selected policy.

```text
      quiet count        requested delay
          0 to 3             30 seconds
         4 to 11             60 seconds
       12 or more           120 seconds
```

This distinction has a direct consequence for recovery. Five identical good observations and thirteen identical good observations produce the same single change event. They end with different delays. The model test for omitted polls constructs both histories. An event journal alone cannot supply the raw replay window.

A boot change, an expired predecessor and an explicit resume can reset the state. An expiry or resume also requires fresh confirmation. The proof must account for these resets, including a reset just outside the retained history.

## The twenty-frame bound

**Proposition.** Under the fixed policy above, two executions with the same final 20 valid input frames have the same final decision, event and requested delay. They continue to agree on every output under any common continuation. For shorter histories, replay the entire available input from the same initial state. The proposition concerns a running evaluator and assumes the same ordered inputs, code and policy.

### Step 1. Recover the decision

Number the shared frames 1 through 20. If a reset occurs from frame 2 onward, its predicate uses the common previous boot and expiry and the common current frame. Both executions reset together. Their state agrees from that point forward.

Otherwise, by frame 8 both executions have exactly the same eight raw classifications. A held input determines the decision immediately. If the latest usable run has length one or two, the preceding hold lies inside the common frames. Confirmation then depends only on the run length and the current eight classifications. A run of at least three usable inputs satisfies every possible requirement. Thus the full decisions agree at frame 8 and at every later frame.

### Step 2. Recover the event and the schedule

Equal consecutive decisions produce equal events from frame 9 onward. Consider the twelve transitions ending at frames 9 through 20. If any produces an event, both quiet counters reset together and remain equal. If none does, both counters reach at least twelve. All larger counts have the same effect on delay. Confirmation also agrees, so the delay at frame 20 agrees.

### Step 3. Preserve the continuation

The previous decisions, retained classifications, pending confirmation state, last boot and expiry now agree. When confirmation is inactive its stored count is irrelevant. Quiet counts above twelve may be replaced by twelve for purposes of predicting behavior. On another common input, the two executions either reset together or apply the same rule to this same effective state. Induction gives equality on every continuation.

The proof relies on the delay threshold, the observation window and the upper bound on confirmations. A future code change that introduces another counter, changes the observations or consults external state requires a fresh proof.

## Why nineteen can fail

Use 1 for available memory and 0 for low memory. All other facts permit work. Both executions start cleanly on the same boot. Their frames have five-second logical spacing and sixty-second validity. The two inputs differ at the first observation only.

```text
A    0 1111 0 11111111111111
B    1 1111 0 11111111111111
```

Both encounter low memory at frame 6. At frame 8, A still sees three changes among the eight classifications. It needs one more good reading. B sees two changes and resumes immediately. A resumes at frame 9. By then their decisions agree, but the last change has occurred one frame later for A.

<!-- FIGURE witness -->

At frame 20 the decision in each run permits work. Neither emits an event. A has eleven unchanged decisions and requests 60 seconds. B has twelve and requests 120 seconds. The final nineteen inputs, the total number of inputs and the final sequence number are the same.

A reconstruction function that receives only those nineteen frames and fixed settings must give one answer for both runs. It is wrong for at least one. Every shorter suffix has the same problem. Together with the upper bound this proves that 20 is the minimum uniform window for this contract.

The number is specific to a contract that includes the result at the cut. A protocol carrying an explicit state summary, including the previous quiet count, might need fewer observations. A protocol that permits a timing discrepancy would require a different lower bound.

## Testing the bound exhaustively

For a second line of evidence, restrict the input to the two memory symbols above. Boot, policy and five-second spacing are fixed. Other wires remain healthy. No input expires and there is no sleep. This defines a smaller problem whose entire reachable state graph can be explored.

A state key keeps the last seven classifications, the previous remaining count, the confirmation flag, useful confirmation progress and the quiet count capped at twelve. Seven classifications suffice for the key because appending the next one completes the eight-place window. In this alphabet the last symbol and the remaining count determine the previous decision. The empty state has its own sentinel. Sequence labels are supplied externally. Under fixed spacing the absolute clock cannot influence the next step.

### From states to suffixes

The graph builder starts empty, tries both symbols and keeps a shortest word for each previously unseen key. It reconstructs each transition by executing the actual evaluator on a representative word plus one symbol. This gives 288 reachable normalized states. We do not claim that this is a minimal automaton.

For a common suffix, collect every state the machine could now occupy. Begin with all reachable states. To extend the suffix, apply the same bit to every member. Record whether their last outputs differ, then collect their successor states. Groups with identical successors can be merged if their word counts are added. A singleton can never branch again under common deterministic input. Its last output is checked before the group is discarded.

```text
S(empty) = set of all reachable normalized states
S(wb)    = { next(q,b)   for q in S(w) }
Y(wb)    = { output(q,b) for q in S(w) }
```

An ending is ambiguous for the current output when the size of Y exceeds one. The size of S tests whether there is still uncertainty about the normalized successor. These are distinct questions. The computation uses the same evaluator as the handoff. It checks the analytical argument through a different procedure, with the same potential for a shared implementation error.

## Four exceptional endings

The state computation separates the visible output at the end of a word from the memory that can influence a future output. For example, among the 8,192 words of length 13, only one can produce two different last outputs. Fifteen still admit different normalized successors. A comparison of replies alone can therefore hide a difference that remains in memory.

<!-- FIGURE curve -->

At length 19 the four ambiguous endings have a simple form. Each contains five symbols followed by fourteen good readings. Prepending 0 or 1 yields requested delays of 60 or 120 seconds respectively. The model tests construct all four pairs directly.

```text
10000 11111111111111       11000 11111111111111
11100 11111111111111       11110 11111111111111
```

No binary word of length 20 leaves a difference in the last output or normalized successor state. The procedure accounts for 1,048,576 words by merging equal sets. It does not launch a million workers.

### A deliberately difficult population

We next fixed the last of the four endings and prepended every eight-bit prefix. Among these 256 histories, the nineteen-frame replay disagreed with the full run 128 times. The twenty-frame replay agreed in all 256. The last prefix bit supplies exactly the information lost by truncation to nineteen.

Half the cases in this challenge failed at width 19 because we selected a distinguishing suffix. Four of the 524,288 possible binary endings at that length are ambiguous when earlier history is unrestricted. Neither calculation estimates the probability of a fault on a laptop. A field frequency needs a sampling design and observations of actual workloads.

## A second implementation of the binary test

Appendix 15 computes a reply directly from a finite word of bits. It measures distances from the last low reading and last decision change. To count changes among the last eight bits, shift the word right by one bit and take the exclusive OR with the unshifted word. Count only the available adjacent pairs, up to seven. This is an independent implementation of the restricted rules by the authors. It uses neither the Python evaluator nor its state graph.

For each length w, take every binary word of that length and compare two histories. One has a leading zero, the other a leading one. Recompute the whole output from the beginning for each history. The calculation compares the final decision, event and delay. It also checks the twenty detailed witness rows and 256 rows of the prefix census.

```text
suffix width    pairs evaluated    unequal replies
          19            524,288                  4
          20          1,048,576                  0
       total          1,572,864                  4
```

The four differences occurred at exactly the four words listed in the preceding chapter. The implementation encodes a ready decision as 10,000, adds zero for no event and adds the delay. Its two answers in each case were 10,060 and 10,120.

### What this check leaves out

These explicit pairs test one earlier bit. They cannot exclude a difference requiring a longer past. The state-set computation considers arbitrary reachable pasts in the binary model. The proof about full input frames is a separate argument. Comparing the three gives a way to locate mistakes in the evaluator, the state reduction or the proposed bound.

```sh
node research/audit.js
```

## The handoff procedure

The original and replacement implement the same policy. This choice isolates state reconstruction from the separate question of upgrading code. A third instance runs without interruption as a reference. A fourth starts cold with only the observation at the cut. It measures what an unprepared restart would lose.

The controller reads each frame once, evaluates it in the reference and original, and checks their agreement. It retains the most recent twenty complete frames up to the cut. At the cut it feeds these in order to the replacement. Intermediate replay replies do not enter the published stream. Only the final replay reply must agree with the reference at the cut.

<!-- FIGURE handoff -->

The original publishes through the cut. Beginning with the next observation, the controller selects the replacement's response if it agrees. The original has already evaluated that same frame. If the replacement is missing or disagrees, the original's checked answer is immediately available for selection, subject to detection and timeout costs. The controller then stops consulting the rejected worker.

### What the procedure buys

The controller never asks a second worker to perform an irreversible action. The experiment can discard a speculative answer because the selected responsibility is pure computation. This makes withdrawal after a failed transfer meaningful. In a package transaction, returning a different answer could never undo a write that had already taken place.

Both implementations process one numbered request at a time. The test keeps the original until the end of the workload. It does not measure the consequences of retiring it early. A controller failure ends the experiment. There is no crash-persistent transaction log and no claim of exactly-once effects on external services.

## Intervention design and results

The workload contains 32 observations. The nominal transfer boundary follows observation 24. We vary the cut from 1 through 30 inclusive, preserving at least two post-cut positions. Every cut is evaluated under each of four conditions. The acceptance rule checks the expected intervention, output ownership, publication count and the correctness of each selected result.

```text
Condition       Intervention                     Required result
none            no disturbance                   transfer at c + 1
before-cut      interrupt at replay of c         keep the original
after-cut       interrupt before c + 2           return at c + 2
wrong-delay     add one second at c + 2          reject at c + 2
```

The fourth condition leaves the decision, event and index intact. It tests whether the observer can detect a timing-only error. In-memory interruption closes a disposable model worker. The Linux procedure, when requested, terminates only a child it created and checks how that child exited.

<!-- FIGURE routing -->

The in-memory campaign produced the specified outcome in all 120 trials. It checked 3,840 published positions. At cut 24 the replacement supplied eight, zero, one and one outputs respectively. After either late fault the original supplied observation 26 and every later response.

The cold control differed on three of nine compared outputs at cut 24. Counting each cut once gave 111 differences over 525 compared positions. These comparisons overlap and reuse the same input. They are deterministic test counts. Treating the positions as independent statistical trials would inflate the evidence.

The campaign also checks an important failure distinction. An unexpected replacement loss fails a trial that requested a clean transfer, even when fallback preserves every output. Loss of the original stops publication. The system records whether continuity and the requested transfer both succeeded.

## Limits of the evidence

### What ran

The first record was produced in an in-memory Python interpreter using Skulpt's Python 3 mode. The production decision and event modules were loaded verbatim, along with the experimental handoff, finite-state checker, workload generator and tests. Eight model tests passed. A separate replay recomputed a canonical file of 17,401 bytes and matched it byte for byte. Appendix 11 contains the JavaScript driver.

The JavaScript pair calculation ran in V8. A separate run of the identity model matched all twelve expected classifications. The command environment could not start a native Linux process. That restricts the result to the model. The packet transport, process lifecycle, system probes and physical timing have procedures and source listings in this edition. Their acceptance status remains open. A passing model cannot be cited as a completed Linux run.

### Threats to validity

**Common implementation.** The reference and replacement both use DecisionEngine. A common policy defect may leave them in agreement. The proof, direct JavaScript pair computation and checks on the selected owner reduce this risk for the claimed property. They do not establish whether the policy itself is desirable.

**Abstraction.** The binary state key is valid only when the other five wires are fixed and healthy, the clock is regular and the boot is unchanged. Its 288-state count cannot be generalized to an arbitrary machine. Other signals and resets appear in separate finite examples and in the argument for valid frames.

**Timing.** A reader can reproduce every result here without measuring a second of real work. The numbers 5, 30, 60 and 120 denote requested future intervals. The fixture injects inputs every five logical seconds independently of those requests. A closed control loop could observe different inputs if scheduling changed.

**Recovery.** The fallback remains current and the publisher survives. Simultaneous loss of both workers, a failing controller, hostile inputs, externally visible writes and a host reboot lie outside the model. No security or availability guarantee follows from the hash of an artifact.

## Reproducing the study

Run the following from a reviewed checkout or from the root of the extracted research kit. Use an ordinary account. The model needs Python 3.8 or newer and only the standard library. The Linux procedure also uses local Unix sockets and process creation. No package installation is part of the experiment.

```sh
python3 -I -B research/reproduce.py
python3 -I -B research/reproduce.py --json
```

The first command runs the model tests and recomputes the witness, prefix census, intervention records and state graph. It compares the results byte for byte with research/evidence.json and checks the restart control against research/identity.json. The JSON option emits one summary on standard output. Test messages go to standard error. A difference fails the check. The reproducer never rewrites the expected record.

### Testing the process boundary

```sh
python3 -I -B research/test_transport.py -v
python3 -I -B research/reproduce.py --native --json
python3 -I -B backend/transfer.py trial --fault wrong-delay
```

The native path starts two copies of the same interpreter using the fixed worker entry point. Local sequenced-packet sockets preserve request boundaries [6]. The parent uses a bounded packet size and a timeout. The trial compares the native routes to the frozen record. The native JSON output includes the step durations. Preserve it separately from the model file.

### Reading a live stream

```sh
python3 -I -B backend/transfer.py observe
```

This separate command reads 32 samples from the host and waits five seconds between them. Allow at least 155 seconds plus probe and processing time. Both workers receive the same input. The command reads aggregate conditions and has no target service argument. Do not interpret a held readiness decision as a failed transfer. Agreement on a hold is a valid result.

## The next physical experiment

A native result requires independent observation of the process boundary. On Linux the two child processes use a socket pair with no listening address. The parent supplies one end as standard input to each child. Each child returns a bounded JSON reply. On a normal close it acknowledges a final message and the parent checks its exit status [6, 7].

The observer samples the system manager, the running kernel relation, power, memory, root storage and the independent protection assessment. It compares a clock that includes suspension with an awake-time clock [8]. A detected sleep crossing a probe invalidates that probe. The engine receives a wake marker and needs fresh evidence before resuming optional work.

### Proposed measurement protocol

Record the edition, input digest, interpreter version, distribution release, power source, memory size and load conditions. Keep identifying information private. Reproduce the model first. Then run the packet tests and the native comparison. Report every timeout, failed check, interrupted trial and exclusion, including the reason for exclusion.

For a timing study, use a fixed cut and paired trials with identical inputs. Measure the original alone, the checked pair without transfer, then the checked pair with replay. Alternate the order across runs. The current controller implements the last condition. The two additional timing baselines must be instrumented and reviewed before making a comparative overhead claim.

Each recorded step runs from receipt of a completed observation to selection and recording of an output. The timer excludes host probing, inter-sample sleep and the progress callback. The first step can include interpreter startup. The cut includes replay. Keep those two costs separate from steady-state observations.

Publish the raw timing sequence, medians and tail quantiles by condition. Report sample sizes and use complete runs as the units of replication. Repeated positions from one trace are correlated. Choose a tolerable service delay before collecting timing results. A declared deadline miss refutes the performance claim even when decisions match.

## Beyond a single component

The next candidate should have one externally verifiable responsibility and a reversible effect restricted to a disposable test system. A real service experiment needs a dependency map that names clients, owners of persistent state, open resources and the possible points of irreversible change. The current plan lists the evaluator's declared input sources. It does not discover all dependencies of a running installation.

### Conditions for advancing the research

**Process evidence.** Demonstrate separate workers and clean shutdown on Linux. Reproduce the forced interruption results and bound the delay before the next result. Have a second operator repeat the test from the book.

**State evolution.** Replace the second worker with a reviewed implementation that represents its state differently. Specify which outputs must agree and which are allowed to change. A semantic upgrade needs a comparison relation appropriate to that upgrade.

**One real effect.** Select a disposable service with an independently observable client. Record accepted requests across the transition and verify durable effects after interruption. Test what happens when an acknowledgement is lost after a write has completed. The present replay proof supplies no answer to that case.

**Retirement.** Demonstrate that the original can be withdrawn without stranding existing clients. Demonstrate recovery after withdrawal. Only then study a dependency chain in an isolated guest.

### Conclusion

A live transition can fail quietly. Two controllers can both say ready while disagreeing about when to look again. For this evaluator, preserving twenty full observations closes that specific gap. The durable research contribution is a way to name what must survive a transfer, construct an experiment capable of falsifying it and publish enough material for another reader to check the result.

## Edition and source integrity

This is a working dissertation by Free Computation. It carries no institutional degree or peer-review claim. Study 01 covers the decision engine, its observation schema, the handoff procedure, controls, tests and replication tools. The rest of Trinity, the operating system and the interpreter are outside the experimental source corpus.

The unchanged decision engine, event schema and Linux observer come from the Trinity Core source at the following revision [9].

```text
a67fdaacbea3457f1c94488d56807557ba3048b762617f9a592132baff0b18c1
```

### How to use the book as a research kit

Save the original PDF and its companion extractor. The extractor is also printed in Appendix 12 and embedded in the PDF. Work in an empty parent directory. The destination must be new. Inspect the sources before running them.

```sh
python3 -I -B unpack.py --book the-living-system.pdf --into study
cd study
python3 -I -B research/reproduce.py
```

The PDF contains twenty named files. Fifteen are code listings, including the book generator. The others are the manuscript, annotation record, two canonical evidence records and license. The extractor checks each name, length and SHA-256 digest before creating the output directory. A digest inside the same PDF detects accidental drift. Independent provenance requires an independently trusted copy or digest.

The evidence records are in JSON. Each table names its columns and stores the rows in order. The campaign's owner strings use A for the original and B for the replacement. The file's SHA-256 digest is

```text
030c9a198098a217a8932f3470bef14da1fff6c77317a15e3afd30e018ffa263
```

The separate restart counterexample produces 2,611 bytes. Regenerate its record directly with python3 -I -B research/identity.py. Its SHA-256 digest is

```text
5ab70cc7ed64357ae1bba9b34d0a6762e81418b9a45aa0e8d5cb30246b7357c3
```

## Rebuilding the edition

The optional JavaScript reproduction driver uses Skulpt [10] supplied by the reader. The Python path has no third-party package dependency. Both paths compare the same handoff evidence. The Python reproducer also checks the restart control. The Skulpt assets used for the in-memory runs had the following SHA-256 digests, in order for skulpt.min.js and skulpt-stdlib.js.

```text
94473ccc404ba8a2726af92c2ac2b3781f38317258df5b832f567c7a94405366
b676fff6cbe0f9859ca4af3e0fc0fde5972c218e5e326f4ab7af2ea12e558352
```

### Portable edition

The book builder takes the verified files and the commentary as inputs. It places each note next to a source region, numbers the original lines and builds the contents from the resulting pagination. It rejects missing notes, unrecognized entries and excessively wide code. Its illustrations read the numerical records directly. Rebuild with Node.js from the kit root.

```sh
node research/audit.js
node research/book.js
node research/book.js --check
python3 -I -B research/unpack.py --check
```

The first command runs the independent binary calculation. The second creates a PDF and a continuous Markdown edition under research. The third compares both files with a fresh build. The fourth reads the embedded records back from the PDF and checks them against the research kit. No external downloads are required for these commands.

### What a successful check means

A byte match shows that the distributed sources and expectations agree. It does not establish who produced the book, whether the original experiments ran on physical hardware or whether a conclusion follows logically. The drawings and the tables share their source. They are two ways of reading a result.

An independent reproduction should identify the edition, record the operating environment and commands, retain all output including errors and describe any changes to this procedure. The second implementation in Appendix 15 is an internal check. A result from an independent group would carry additional weight.

## References and materials

[1] Fred B. Schneider. [The State Machine Approach, A Tutorial](https://www.cs.cornell.edu/fbs/publications/ibmFault.sm.pdf). Fault-Tolerant Distributed Computing, Lecture Notes in Computer Science 448, 1990, pp. 18-41.

[2] M. Perles, M. O. Rabin and E. Shamir. [The Theory of Definite Automata](https://doi.org/10.1109/PGEC.1963.263534). IEEE Transactions on Electronic Computers EC-12(3), 1963, pp. 233-243.

[3] A. Baumann, G. Heiser, J. Appavoo, D. Da Silva, O. Krieger, R. W. Wisniewski and J. Kerr. [Providing Dynamic Update in an Operating System](https://www.usenix.org/legacy/event/usenix05/tech/general/full_papers/baumann/baumann.pdf). USENIX Annual Technical Conference, 2005.

[4] C. Giuffrida, A. Kuijsten and A. S. Tanenbaum. [Safe and Automatic Live Update for Operating Systems](https://download.vusec.net/papers/asplos-2013.pdf). ASPLOS, 2013.

[5] J. Mohan, A. Martinez, S. Ponnapalli, P. Raju and V. Chidambaram. [Finding Crash-Consistency Bugs with Bounded Black-Box Crash Testing](https://www.usenix.org/conference/osdi18/presentation/mohan). OSDI, 2018, pp. 33-50.

[6] Linux man-pages project. [Local socket communication, unix(7)](https://man7.org/linux/man-pages/man7/unix.7.html). See sequenced-packet semantics.

[7] Python Software Foundation. [Socket interfaces](https://docs.python.org/3/library/socket.html) and [subprocess management](https://docs.python.org/3/library/subprocess.html). See socket pairs, descriptor duplication, process creation and termination.

[8] Python Software Foundation. [Time access and conversions](https://docs.python.org/3/library/time.html). See CLOCK_BOOTTIME, monotonic and monotonic_ns.

[9] Free Computation. [Trinity decision engine](https://github.com/freecomputation/trinity/blob/a67fdaacbea3457f1c94488d56807557ba3048b762617f9a592132baff0b18c1/console_core/decision_engine.py). Source revision reproduced in this edition.

[10] Skulpt project. [Skulpt in-browser Python](https://skulpt.org/) and [module entry point](https://github.com/skulpt/skulpt/blob/master/main.js). The two interpreter asset digests are included in the reproduction notes.

[11] M. Abadi and L. Lamport. [The Existence of Refinement Mappings](https://lamport.azurewebsites.net/pubs/abadi-existence.pdf). Digital Equipment Corporation, Systems Research Center, report 29, 1988.

[12] M. P. Herlihy and J. M. Wing. [Linearizability, a Correctness Condition for Concurrent Objects](https://cs.brown.edu/people/mph/HerlihyW90/p463-herlihy.pdf). ACM Transactions on Programming Languages and Systems, 1990.

[13] Free Computation. [Trinity project handoff record](https://github.com/freecomputation/trinity/blob/a67fdaacbea3457f1c94488d56807557ba3048b762617f9a592132baff0b18c1/HANDOFF.md). Earlier guest interruptions, offline installer trial and P3 worker checkpoint. Project report.

[14] Free Computation. [Guest launcher, comparison and relay operations](https://github.com/freecomputation/trinity/blob/a67fdaacbea3457f1c94488d56807557ba3048b762617f9a592132baff0b18c1/guest_launcher.py#L267-L300). Source for the historical worker procedure.

[15] Debian project. [Debian GNU/Hurd](https://www.debian.org/ports/hurd/index). Overview of GNU Mach and the Hurd servers.

[16] Free Computation. [GNU Linux-libre study and recovery](https://github.com/freecomputation/trinity/blob/a67fdaacbea3457f1c94488d56807557ba3048b762617f9a592132baff0b18c1/docs/kernel.md). Source control and naming of the independent kernel study.

[17] K. Boos, N. Liyanage, R. Ijaz and L. Zhong. [Theseus, an Experiment in Operating System Structure and State Management](https://www.usenix.org/conference/osdi20/presentation/boos). OSDI, 2020.

[18] Linux kernel project. [Livepatch](https://docs.kernel.org/livepatch/livepatch.html). Function replacement and consistency model. Documentation consulted in December 2026.

[19] C. M. Hayden, E. K. Smith, M. Denchev, M. Hicks and J. S. Foster. [Kitsune, Efficient, General-purpose Dynamic Software Updating for C](https://mhicks.me/papers/kitsune.pdf). OOPSLA, 2012.

[20] M. Siniavine and A. Goel. [Seamless Kernel Updates](https://www.eecg.toronto.edu/~ashvin/publications/seamless-kernel-updates-dsn2013.pdf). DSN, 2013.

[21] S. Kashyap, C. Min, B. Lee, T. Kim and P. Emelyanov. [Instant OS Updates via Userspace Checkpoint-and-Restart](https://www.usenix.org/conference/atc16/technical-sessions/presentation/kashyap). USENIX Annual Technical Conference, 2016.

[22] K. Terada and H. Yamada. [Shortening Downtime of Reboot-Based Kernel Updates Using Dwarf](https://www.jstage.jst.go.jp/article/transinf/E101.D/12/E101.D_2017EDP7397/_article). IEICE Transactions on Information and Systems, 2018.

[23] Linux kernel project. [Live Update Orchestrator](https://www.kernel.org/doc/html/latest/core-api/liveupdate.html). Documentation consulted in December 2026.

[24] Columbia University, Software Systems Laboratory. [Zap, Transparent Checkpoint-Restart and Migration Using Operating System Virtualization](https://systems.cs.columbia.edu/projects/zap/). Project description.

[25] CRIU project. [Checkpoint and Restore in Userspace](https://criu.org/Main_Page). Project and documentation index.

[26] G. Zellweger, S. Gerber, K. Kourtis and T. Roscoe. [Decoupling Cores, Kernels, and Operating Systems](https://www.usenix.org/conference/osdi14/technical-sessions/presentation/zellweger). OSDI, 2014.

[27] Popcorn Linux project. [Overview of the replicated-kernel system](https://popcornlinux.org/overview/). Architecture and execution migration.

[28] M. Le and Y. Tamir. [ReHype, Enabling VM Survival Across Hypervisor Failures](https://web.cs.ucla.edu/~tamir/papers/vee11.pdf). VEE, 2011.

[29] S. Doddamani, P. Sinha, H. Lu, T. K. Cheng, H. H. Bagdi and K. Gopalan. [Fast and Live Hypervisor Replacement](https://huilucs.github.io/pubs/doddamani19fast.pdf). VEE, 2019.

[30] P. Tatashin. [OrphanVM, The Caretaker approach for Live Update](https://lkml.indiana.edu/hypermail/linux/kernel/2612.0/17050.html). Linux kernel mailing list, RFC v2, December 2026. Design proposal.

[31] A. Depoutovitch and M. Stumm. [Otherworld, Giving Applications a Chance to Survive OS Kernel Crashes](https://www.eecg.utoronto.ca/~stumm/Depoutovitch-EuroSys10.html). EuroSys, 2010.

[32] M. M. Swift, M. Annamalai, B. N. Bershad and H. M. Levy. [Recovering Device Drivers](https://www.usenix.org/legacy/events/osdi04/tech/swift/swift_html/index.html). OSDI, 2004.
