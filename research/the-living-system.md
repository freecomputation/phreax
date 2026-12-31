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

## Source atlas

Each entry gives the role of a structure and its first source line. The complete listing follows the commentary. The PDF also embeds the exact files.

## Appendix 01 / console_core/event_matrix.py

The event schema is the interface between observation and policy. FIELDS closes the vocabulary of each wire. ORIGINS names the reader behind it. The experiment needs this shared language because two workers cannot meaningfully compare differently normalized inputs. No function in this file contacts the host.

SHA-256  b43b8067378beaa9b4c5c025626bcaaf7dce28cf07b4f25847bafb4c25493d2e

**L23 / snapshot**

Build a fresh dictionary in the vocabulary's fixed order. Missing readings become unknown instead of inheriting good news from a previous sample. Unexpected fields and values fail validation. This makes loss of information visible to the policy and gives replay the same ordering as the original.

**L36 / frame**

Associate the facts with a boot, a timestamp and an expiry computed from a bounded lifetime. Strict integer tests exclude booleans, which Python otherwise accepts as small integers. The handoff uses this constructor both when it creates an observation and when a replica receives one.

**L44 / current**

Accept the half-open interval from observation time up to expiry on the same known boot. A future, expired or foreign frame becomes an entirely unknown snapshot. The optional live reader calls this after sampling so a slow or invalid observation cannot look current merely because it arrived last.

**L51 / pattern**

Count distinct observed boots in each category using sets. Repeated polls within one boot should contribute once. This existing history helper is printed with its module for fidelity. It supplies no reconstruction state in this experiment.

```python
"""event-matrix keeps observations distinct from the decisions that consume them."""

FIELDS = {
    'system': ('initializing', 'starting', 'running', 'degraded', 'maintenance',
               'stopping', 'offline', 'unknown'),
    'kernel': ('expected', 'fallback', 'different', 'untracked', 'unknown'),
    'power': ('external', 'battery', 'unknown'),
    'memory': ('available', 'low', 'unknown'),
    'storage': ('available', 'low', 'unknown'),
    'security-guardian': ('monitoring', 'high', 'review', 'degraded', 'inactive', 'failed', 'transition', 'unknown'),
}

ORIGINS = {
    'system': 'systemd',
    'kernel': 'kernel-release',
    'power': 'power-supply',
    'memory': 'proc-meminfo',
    'storage': 'root-filesystem',
    'security-guardian': 'security-guardian',
}


def snapshot(values):
    """An omitted observation becomes unknown, never the last known value."""
    if not isinstance(values, dict) or set(values) - set(FIELDS):
        raise ValueError('expected a system snapshot')
    result = {}
    for name, choices in FIELDS.items():
        value = values.get(name, 'unknown')
        if value not in choices:
            raise ValueError('invalid observation for ' + name)
        result[name] = value
    return result


def frame(facts, boot, at, lifetime):
    """Build one complete observation from local readings in boot-time seconds."""
    if (type(boot) is not int or boot < 0 or type(at) is not int or at < 0
            or type(lifetime) is not int or not 1 <= lifetime <= 7200):
        raise ValueError('invalid observation clock')
    return {'boot': boot, 'at': at, 'expires': at + lifetime, 'facts': snapshot(facts)}


def current(record, boot, now):
    """A different boot, an expired reading or a future reading has no authority."""
    if not boot or record['boot'] != boot or now < record['at'] or now >= record['expires']:
        return snapshot({})
    return snapshot(record['facts'])


def pattern(records):
    """Count observed boots, never polling frequency or time in a state."""
    seen = set()
    fallback = set()
    low_memory = set()
    failed_service = set()
    for record in records:
        boot = record['boot']
        if boot == 0:
            continue
        facts = record['facts']
        seen.add(boot)
        if facts.get('kernel') == 'fallback':
            fallback.add(boot)
        if facts.get('memory') == 'low':
            low_memory.add(boot)
        if facts.get('security-guardian') == 'failed':
            failed_service.add(boot)
    return {'boots': len(seen), 'fallback_boots': len(fallback),
            'low_memory_boots': len(low_memory), 'security_guardian_failure_boots': len(failed_service)}
```

## Appendix 02 / console_core/decision_engine.py

This is the unchanged component under study. MESSAGES holds explanations for reason codes. Decisions carry the compact codes and facts so presentation changes cannot affect equality. The program separates a single-sample classification from the stateful policy that remembers prior classifications.

SHA-256  b7fe7e57f5ed9d71d23e549e57665ce802d32d1ccab0923d4108c50a8bb4eda9

**L31 / decide**

Normalize six facts, accumulate every reason to wait and choose a mode in a fixed priority order. A remaining confirmation becomes a settling reason only if the facts otherwise permit work. This separation lets step compute raw eligibility before it applies history. Two holds with different reasons must remain distinguishable.

**L79 / transition**

Compare complete decisions. A first result produces an observation, a permission change produces resume or defer, and other differences produce update. Equal decisions return None. That last branch suppresses repeated events but also creates the missing-poll problem demonstrated by the change-log test.

**L90 / kernel_state**

Classify a release name against two explicitly distinct trial names. An unconfigured comparison yields untracked. A mismatched trial yields different. These labels support a policy decision without treating a string comparison as evidence of provenance. The binary study holds this wire at untracked.

**L104 / power_state**

Combine battery and external-supply readings. Discharging together with an online or charging signal is contradictory and yields unknown. This matters because falsely reporting external power could permit optional work. Only the optional host reader calls this helper.

**L122 / headroom**

Turn a value and a threshold into available, low or unknown. A negative reading cannot establish capacity. Sharing this rule keeps the memory and storage wires comparable while permitting different byte thresholds.

**L128 / DecisionEngine**

Keep the history-sensitive part of policy in one object. A separate instance belongs to each role, preventing an apparent successful transfer caused by sharing a counter. The theorem describes observable equivalence between such objects, even if redundant fields differ.

**L131 / DecisionEngine.__init__**

Save the interval and startup rule, choose two ordinary confirmations and initialize transient state. The experiment fixes the interval at thirty and confirm_start at false. Changing either changes the contract that must be tested.

**L137 / DecisionEngine.reset**

Forget the previous decision, streaks, recent classifications, boot and expiry while retaining policy settings. The next observation must establish a new baseline. This prevents stale evidence from a prior boot or an interrupted observation window from silently carrying forward.

**L146 / DecisionEngine.step**

Reset at a boot, expiry or wake boundary. Record the latest eight raw eligibility bits and count adjacent flips. A hold clears the recovery streak. During recovery three or more flips require three good readings. Finally classify the event and update quiet. The order matters because the new bit must affect the current confirmation threshold.

**L173 / DecisionEngine.delay**

Use five seconds while settling and lengthen the base interval after four and twelve quiet transitions. The capped multiplier makes any larger count observationally equivalent. This is the second term of the twenty-frame proof and the field deliberately falsified in the wrong-delay intervention.

```python
"""Decision rules for system-coordinator. No I/O, privileged operations or stored authority."""

from event_matrix import snapshot

MESSAGES = {
    'settling': 'Waiting for consecutive good observations before resuming.',
    'shutdown': 'The system is stopping. Finish work already in progress.',
    'startup': 'Wait for the system to finish starting.',
    'maintenance': 'The system is in rescue or emergency mode.',
    'degraded': 'The system manager reports failed units.',
    'system-unknown': 'System readiness is unavailable.',
    'fallback': 'The fallback kernel booted. Review the trial in the recovery-manager block.',
    'different': 'The running release matches neither trial entry.',
    'kernel-unknown': 'The kernel release could not be checked.',
    'battery': 'Defer optional work until external power returns.',
    'power-unknown': 'External power could not be confirmed.',
    'memory-low': 'Available memory is below the observation threshold.',
    'memory-unknown': 'Available memory could not be measured.',
    'storage-low': 'Free space on the root filesystem is low.',
    'storage-unknown': 'Free space on the root filesystem is unknown.',
    'security-guardian-high': 'security-guardian reports a high finding. Check its report.',
    'security-guardian-review': 'security-guardian has findings to review.',
    'security-guardian-degraded': 'security-guardian reports incomplete monitoring or unknown findings.',
    'security-guardian-inactive': 'The security-guardian service is inactive.',
    'security-guardian-failed': 'The security-guardian service failed. Review its own report.',
    'security-guardian-transition': 'Wait for the security-guardian service to settle.',
    'security-guardian-unknown': 'The security-guardian service state is unavailable.',
}


def decide(values, remaining=0):
    facts = snapshot(values)
    state = facts['system']
    reasons = []
    if state == 'stopping':
        reasons.append('shutdown')
    elif state in ('initializing', 'starting'):
        reasons.append('startup')
    elif state in ('degraded', 'maintenance'):
        reasons.append(state)
    elif state != 'running':
        reasons.append('system-unknown')

    if facts['kernel'] in ('fallback', 'different'):
        reasons.append(facts['kernel'])
    elif facts['kernel'] == 'unknown':
        reasons.append('kernel-unknown')
    if facts['power'] != 'external':
        reasons.append('battery' if facts['power'] == 'battery' else 'power-unknown')
    for resource in ('memory', 'storage'):
        if facts[resource] != 'available':
            reasons.append(resource + '-' + facts[resource])
    if facts['security-guardian'] != 'monitoring':
        reasons.append('security-guardian-' + facts['security-guardian'])

    if type(remaining) is not int or remaining < 0 or remaining > 2:
        raise ValueError('invalid stability window')
    if remaining and not reasons:
        reasons.append('settling')

    if state == 'stopping':
        mode = 'stopping'
    elif state in ('initializing', 'starting'):
        mode = 'starting'
    elif state == 'maintenance' or facts['kernel'] in ('fallback', 'different'):
        mode = 'recovery'
    elif state == 'degraded' or facts['security-guardian'] in ('high', 'review', 'degraded', 'inactive', 'failed'):
        mode = 'review'
    elif any(item.endswith('-unknown') for item in reasons):
        mode = 'observing'
    elif reasons:
        mode = 'waiting'
    else:
        mode = 'ready'
    return {'mode': mode, 'optional_work': 'hold' if reasons else 'allow',
            'reasons': reasons, 'remaining': remaining, 'facts': facts}


def transition(previous, current):
    """Select an event only when the observed decision or its basis changed."""
    if previous == current:
        return None
    if previous is None:
        return 'observed'
    if previous['optional_work'] != current['optional_work']:
        return 'resume' if current['optional_work'] == 'allow' else 'defer'
    return 'update'


def kernel_state(release, expected=None, fallback=None):
    if not release:
        return 'unknown'
    if expected is None and fallback is None:
        return 'untracked'
    if not expected or not fallback or expected == fallback:
        raise ValueError('a trial requires two distinct kernel releases')
    if release == expected:
        return 'expected'
    if release == fallback:
        return 'fallback'
    return 'different'


def power_state(supplies):
    """An online input or a charging battery confirms external power."""
    discharging = False
    charging = False
    online = False
    for kind, state in supplies:
        if kind == 'Battery':
            if state == 'Charging':
                charging = True
            if state == 'Discharging':
                discharging = True
        elif kind in ('Mains', 'USB', 'USB_C', 'USB_PD', 'Wireless') and state == '1':
            online = True
    if discharging:
        return 'unknown' if charging or online else 'battery'
    return 'external' if charging or online else 'unknown'


def headroom(value, minimum):
    if value is None or value < 0:
        return 'unknown'
    return 'available' if value >= minimum else 'low'


class DecisionEngine:
    """React immediately to a hold. Require stability before a restart."""

    def __init__(self, interval=30, confirm_start=False):
        self.interval = interval
        self.confirm_start = confirm_start
        self.confirmations = 2
        self.reset()

    def reset(self):
        self.previous = None
        self.clear = 0
        self.recent = []
        self.quiet = 0
        self.needs_confirmation = self.confirm_start
        self.boot = None
        self.expires = None

    def step(self, values, boot=0, at=None, expires=None, *, resumed=False):
        expired = at is not None and self.expires is not None and at >= self.expires
        if self.boot != boot or expired or resumed:
            self.reset()
            self.boot = boot
            if expired or resumed:
                self.needs_confirmation = True
        self.expires = expires
        raw = decide(values)
        good = raw['optional_work'] == 'allow'
        self.recent = (self.recent + [good])[-8:]
        if not good:
            self.clear = 0
            self.needs_confirmation = True
        elif self.needs_confirmation:
            self.clear += 1
            changes = sum(a != b for a, b in zip(self.recent, self.recent[1:]))
            required = 3 if changes >= 3 else self.confirmations
            if self.clear < required:
                raw = decide(values, required - self.clear)
            else:
                self.needs_confirmation = False
        event = transition(self.previous, raw)
        self.quiet = self.quiet + 1 if event is None else 0
        self.previous = raw
        return raw, event

    def delay(self):
        """Poll less often when quiet. Confirm recovery promptly."""
        if self.previous and self.previous['remaining']:
            return min(self.interval, 5)
        multiple = 4 if self.quiet >= 12 else 2 if self.quiet >= 4 else 1
        return min(self.interval * multiple, max(120, self.interval))
```

## Appendix 03 / backend/handoff.py

This module defines the experiment independently of the transport. WINDOW is the proved limit, COUNT the fixed trace size and CUT the default boundary. GOOD fixes the five wires outside the binary manipulation. A single control loop owns the published trace. The workers only return proposed answers.

SHA-256  492f089818629600b28ea1e0a9e90212e66ef2be365daff08541174254a195b8

**L15 / TrialError**

Signal a violation that defeats the experiment's contract. A broken original, an invalid input order or an incomplete stream belongs here. Treating these as recoverable candidate failures would let a trial claim success after losing its reference path.

**L19 / Unavailable**

Represent a missing answer from a worker. The controller distinguishes this condition from a well-formed but wrong reply. A missing answer from the replacement allows fallback only because the original has already handled this same input.

**L23 / observation**

Attach a positive sequence number and a boolean wake marker to a validated frame. An index identifies a position independently of whether two consecutive values happen to be equal. Strict types prevent True from impersonating index one.

**L31 / fixture**

Expand an explicit bit string into complete observations, with a fixed boot and five-second logical spacing. A zero changes only available memory. Holding the other inputs constant isolates a mechanism and makes every sequence independently reconstructible.

**L40 / workload**

Choose a thirty-two-frame input whose default cut ends at the distinguishing twenty-frame example. Eight subsequent positions test continued routing and a later memory hold. The trace intentionally stresses the boundary and carries no field-frequency interpretation.

**L45 / Replica**

Encapsulate a private evaluator and its last accepted index. A new instance needs only the normal step interface, which avoids copying Python object memory. Isolation between objects is essential to the in-memory experiment.

**L48 / Replica.__init__**

Create the fixed policy from a clean start and leave the previous index unset. A reconstructed worker can start at an interior sequence number because a replay window need not begin at the first system observation.

**L52 / Replica.feed**

Require a complete frame, reconstruct it through the schema and reject gaps after the first index. Execute one ordinary step and return the full decision, event and requested delay under that same index. This gives both transports one definition of a response.

**L69 / identical**

Require structural equality with a trusted reference reply and exact integer types on numeric fields. Python treats False and zero as equal. The strict reply test shows how such a substitution could otherwise slip through a dictionary comparison.

**L76 / forward**

Convert an absent or invalid original answer into a terminal error. The specified experiment keeps the original available for every fallback, so continuing after its loss would change the research question halfway through a run.

**L83 / exercise**

Advance the uninterrupted control and original first. Replay at most twenty frames into a separate replacement. Its early replay answers stay private. Compare the cut and every later answer, publish one selected result, and latch rejection after the first mismatch. The original remains current even while the replacement supplies outputs.

**L141 / Intervention**

Wrap only the proposed replacement. The workload, control, original and selection rule remain unchanged between treatments. This isolates the intended difference and keeps a test fault from contaminating the reference response.

**L144 / Intervention.__init__**

Reject unknown treatments and place the disturbance at the cut or two steps later. The latter timing guarantees a successful replacement output before withdrawal. The fired flag distinguishes the intended disturbance from an earlier unexpected failure.

**L152 / Intervention.feed**

At the chosen index either interrupt the worker or alter only its delay by one second. Returning a modified copy preserves the worker's own object. Every unaffected observation goes straight through, which lets a route test isolate the effect of one disturbance.

**L163 / trial**

Compare the observed outcome, exact rejection location and reason, intervention flag and number of answers from the replacement against the protocol. Even a fully covered trace fails this acceptance check when a transfer was required but the candidate vanished unexpectedly.

```python
"""A bounded, serial handoff experiment for the fixed-policy decision engine."""

from decision_engine import DecisionEngine
from event_matrix import FIELDS, frame


WINDOW = 20
COUNT = 32
CUT = 24
FAULTS = ('none', 'before-cut', 'after-cut', 'wrong-delay')
GOOD = {'system': 'running', 'power': 'external', 'storage': 'available',
        'security-guardian': 'monitoring', 'kernel': 'untracked', 'memory': 'available'}


class TrialError(Exception):
    """The trial cannot establish an uninterrupted output stream."""


class Unavailable(Exception):
    """A disposable worker failed to provide a usable reply."""


def observation(seq, facts, boot, at, lifetime, resumed=False):
    if type(seq) is not int or seq < 1 or type(resumed) is not bool:
        raise ValueError('invalid sequence number or wake marker')
    row = frame(facts, boot, at, lifetime)
    row.update(seq=seq, resumed=resumed)
    return row


def fixture(bits):
    """Each bit is a complete frame. Only memory changes between frames."""
    if not bits or set(bits) - {'0', '1'}:
        raise ValueError('expected a nonempty binary memory trace')
    return [observation(i, dict(GOOD, memory='available' if bit == '1' else 'low'),
                        1, (i - 1) * 5, 60)
            for i, bit in enumerate(bits, 1)]


def workload():
    # The last 20 inputs at the default cut expose a delay error at width 19.
    return fixture('1111' + '0' + '11110' + '1' * 14 + '11011110')


class Replica:
    """The replacement reconstructs state through the ordinary step interface."""

    def __init__(self):
        self.engine = DecisionEngine(interval=30, confirm_start=False)
        self.last = None

    def feed(self, row):
        if (not isinstance(row, dict) or
                set(row) != {'seq', 'facts', 'boot', 'at', 'expires', 'resumed'} or
                not isinstance(row['facts'], dict) or set(row['facts']) != set(FIELDS) or
                type(row['expires']) is not int or type(row['at']) is not int):
            raise ValueError('invalid input frame')
        item = observation(row['seq'], row['facts'], row['boot'], row['at'],
                           row['expires'] - row['at'], row['resumed'])
        if self.last is not None and item['seq'] != self.last + 1:
            raise ValueError('nonconsecutive input')
        result, event = self.engine.step(item['facts'], item['boot'], item['at'],
                                         item['expires'], resumed=item['resumed'])
        self.last = item['seq']
        return {'seq': self.last, 'decision': result, 'event': event,
                'delay': self.engine.delay()}


def identical(reply, reference):
    """Reject missing fields, extra fields and boolean substitutes for integers."""
    return (isinstance(reply, dict) and reply == reference and
            type(reply['seq']) is int and type(reply['delay']) is int and
            type(reply['decision']['remaining']) is int)


def forward(worker, row):
    try:
        return worker.feed(row)
    except (Unavailable, ValueError) as error:
        raise TrialError('original worker unavailable') from error


def exercise(rows, original, replacement, cut=CUT, progress=None):
    """Only this loop publishes. A shadow worker cannot commit an observation."""
    if type(cut) is not int or not 1 <= cut <= COUNT - 2:
        raise ValueError('cut must leave at least two observations')
    control = Replica()
    cold = Replica()
    buffer = []
    trace = []
    replays = 0
    changes = 0
    rejection = None
    owner = 'original'
    for number, row in enumerate(rows, 1):
        if (number > COUNT or not isinstance(row, dict) or row.get('seq') != number):
            raise TrialError('missing, repeated or extra observation')
        expected = control.feed(row)
        baseline = forward(original, row)
        if not identical(baseline, expected):
            raise TrialError('original worker disagrees with control')
        selected = baseline
        if number <= cut:
            buffer = (buffer + [row])[-WINDOW:]
        if number >= cut:
            if not identical(cold.feed(row), expected):
                changes += 1
            if rejection is None:
                try:
                    if number == cut:
                        for prior in buffer:
                            reply = replacement.feed(prior)
                            replays += 1
                    else:
                        reply = replacement.feed(row)
                    if not identical(reply, expected):
                        rejection = {'seq': number, 'reason': 'mismatch'}
                    elif number > cut:
                        selected = reply
                        owner = 'replacement'
                except (Unavailable, ValueError):
                    rejection = {'seq': number, 'reason': 'unavailable'}
                if rejection:
                    owner = 'original'
        if selected['seq'] != len(trace) + 1 or not identical(selected, expected):
            raise TrialError('publication would break continuity')
        trace.append({'seq': number, 'owner': owner, 'event': selected['event'],
                      'mode': selected['decision']['mode'], 'delay': selected['delay']})
        if progress:
            progress(number, owner, rejection)
    if len(trace) != COUNT:
        raise TrialError('incomplete observation stream')
    delivered = sum(row['owner'] == 'replacement' for row in trace)
    outcome = 'transferred' if not rejection else ('returned' if delivered else 'retained')
    return {'cut': cut, 'window': WINDOW, 'published': len(trace),
            'replacement_outputs': delivered, 'replay_replies': replays,
            'cold_differences': changes, 'rejection': rejection, 'outcome': outcome,
            'trace': trace}


class Intervention:
    """Apply one declared intervention to the disposable replacement only."""

    def __init__(self, worker, cut, fault):
        if fault not in FAULTS:
            raise ValueError('unknown intervention')
        self.worker = worker
        self.at = cut if fault == 'before-cut' else cut + 2
        self.fault = fault
        self.fired = False

    def feed(self, row):
        if row['seq'] == self.at and self.fault != 'none':
            self.fired = True
            if self.fault == 'wrong-delay':
                reply = self.worker.feed(row)
                return dict(reply, delay=reply['delay'] + 1)
            self.worker.interrupt()
            raise Unavailable('replacement interrupted')
        return self.worker.feed(row)


def trial(rows, original, replacement, cut=CUT, fault='none', progress=None):
    probe = Intervention(replacement, cut, fault)
    report = exercise(rows, original, probe, cut, progress)
    expected = {'none': 'transferred', 'before-cut': 'retained',
                'after-cut': 'returned', 'wrong-delay': 'returned'}[fault]
    rejection = report['rejection']
    reason = 'mismatch' if fault == 'wrong-delay' else 'unavailable'
    expected_error = None if fault == 'none' else {'seq': probe.at, 'reason': reason}
    routed = COUNT - cut if fault == 'none' else int(fault != 'before-cut')
    report.update(fault=fault, passed=(report['outcome'] == expected and
                  rejection == expected_error and probe.fired == (fault != 'none') and
                  report['replacement_outputs'] == routed))
    return report
```

## Appendix 04 / research/study01.py

This is the experiment driver for the claims reported in the text. It builds observations from explicit bit strings, keeps negative controls, checks the prescribed route independently of the controller's pass label and returns data without reading a file or system clock.

SHA-256  ddf3e223af6e0883ab98d97c9575fbf718fd8d2efc50db4977b7e32c0ce5bb68

**L7 / MemoryWorker**

Use the production replica with a small in-memory lifecycle. This tests the controller's handling of a missing proposal without claiming that an operating system scheduled or terminated a process.

**L10 / MemoryWorker.__init__**

Call the real replica constructor and add a closed flag. The model differs from an ordinary evaluator only by its ability to record an interruption.

**L14 / MemoryWorker.interrupt**

Set the closed flag while retaining the object. Keeping the object lets a later access expose an accidental retry, which deleting it might obscure behind a different error.

**L17 / MemoryWorker.feed**

Reject any call after interruption and delegate all earlier work to the real evaluator. A retry would be a protocol violation, even if an answer happened to match the reference.

**L23 / evaluate**

Construct a new replica for each input sequence and return every reply. Isolating the runs prevents the negative control from borrowing state from the reference and makes intermediate disagreements available for inspection.

**L28 / witness**

Create two twenty-frame histories with a common nineteen-frame suffix. Record both confirmation counts, events and delays at every step. The final assertion requires the visible decision and event to agree while the delays differ. A pair differing only in current input would prove nothing about retained history.

**L47 / census**

Enumerate the 256 possible eight-bit prefixes in numeric order. Each produces a full evaluation and two truncated evaluations. Store both disagreement indicators per prefix so a reader can check totals without relying on prose or a graph.

**L66 / campaign**

Cross all thirty cuts with the four treatments. Recompute cold differences and reconstruct the intended owner at every index from the treatment schedule. Compare that expectation with the complete selected trace. The owner string and replay count make partial transfers and retained routes inspectable.

**L99 / evidence**

Collect the separating pair, challenge census and intervention records. Reject changes to the stated totals before comparing the entire file. These assertions are regression expectations derived from this study. They are not evidence of prospective registration.

```python
"""Deterministic observations for The Living System, study 01. No OS access."""

from handoff import COUNT, CUT, FAULTS, WINDOW, Replica, TrialError
from handoff import fixture, identical, trial, workload


class MemoryWorker(Replica):
    """The in-memory intervention never launches or signals a process."""

    def __init__(self):
        super().__init__()
        self.closed = False

    def interrupt(self):
        self.closed = True

    def feed(self, row):
        if self.closed:
            raise TrialError('a discarded worker was reused')
        return super().feed(row)


def evaluate(rows):
    engine = Replica()
    return [engine.feed(row) for row in rows]


def witness():
    suffix = '11110' + '1' * 14
    left = evaluate(fixture('0' + suffix))
    right = evaluate(fixture('1' + suffix))
    columns = ['seq', 'memory_a', 'memory_b', 'remaining_a', 'remaining_b',
               'event_a', 'event_b', 'delay_a', 'delay_b']
    rows = []
    for a, b in zip(left, right):
        x, y = a['decision'], b['decision']
        rows.append([a['seq'], x['facts']['memory'], y['facts']['memory'],
                     x['remaining'], y['remaining'], a['event'], b['event'],
                     a['delay'], b['delay']])
    if (left[-1]['decision'] != right[-1]['decision'] or
            left[-1]['event'] != right[-1]['event'] or
            [left[-1]['delay'], right[-1]['delay']] != [60, 120]):
        raise TrialError('distinguishing pair changed')
    return {'common_suffix': suffix, 'columns': columns, 'rows': rows}


def census():
    """Cross every eight-bit prefix with a fixed 19-frame challenge."""
    suffix = '11110' + '1' * 14
    answers = []
    for index in range(256):
        prefix = bin(index)[2:].zfill(8)
        rows = fixture(prefix + suffix)
        reference = evaluate(rows)[-1]
        narrow = evaluate(rows[-19:])[-1]
        proposed = evaluate(rows[-WINDOW:])[-1]
        answers.append([prefix, reference['delay'], narrow['delay'], proposed['delay'],
                        int(not identical(narrow, reference)),
                        int(not identical(proposed, reference))])
    return {'columns': ['prefix', 'control_delay', 'width19_delay', 'width20_delay',
                        'width19_difference', 'width20_difference'],
            'rows': answers, 'mismatches_19': sum(a[4] for a in answers),
            'mismatches_20': sum(a[5] for a in answers)}


def campaign():
    """Run every eligible cut with and without the three interventions."""
    rows = workload()
    reference = evaluate(rows)
    records = []
    examples = {}
    for cut in range(1, COUNT - 1):
        for fault in FAULTS:
            result = trial(rows, MemoryWorker(), MemoryWorker(), cut, fault)
            if not result['passed'] or len(result['trace']) != COUNT:
                raise TrialError('intervention did not have the specified outcome')
            cold = evaluate(rows[cut - 1:])
            differences = sum(a != b for a, b in zip(reference[cut - 1:], cold))
            if result['cold_differences'] != differences:
                raise TrialError('cold control count changed')
            owners = []
            for n, (actual, expected) in enumerate(zip(result['trace'], reference), 1):
                changed = n > cut and (fault == 'none' or
                                       (fault in ('after-cut', 'wrong-delay') and n == cut + 1))
                owner = 'replacement' if changed else 'original'
                if actual != {'seq': n, 'owner': owner, 'event': expected['event'],
                              'mode': expected['decision']['mode'], 'delay': expected['delay']}:
                    raise TrialError('unexpected publication or route')
                owners.append('B' if changed else 'A')
            records.append([cut, fault, result['outcome'], result['replay_replies'],
                            differences, ''.join(owners)])
            if cut == CUT:
                examples[fault] = result['rejection']
    return {'columns': ['cut', 'fault', 'outcome', 'replay_replies', 'cold_differences', 'owners'],
            'rows': records, 'default_rejections': examples,
            'trials': len(records), 'publications': len(records) * COUNT}


def evidence():
    pair = witness()
    width = census()
    trials = campaign()
    if (width['mismatches_19'], width['mismatches_20'], trials['trials']) != (128, 0, 120):
        raise TrialError('study did not reproduce the specified expectations')
    return {'format': 1, 'study': 'handoff-01', 'execution': 'in-memory',
            'witness': pair, 'census': width, 'campaign': trials}
```

## Appendix 05 / research/finite.py

This calculation explores a finite projection of the real evaluator under a fixed binary workload. The projection removes clock and label differences that cannot influence the next response in this setting. It is deliberately separate from the Linux process test.

SHA-256  e8c4d4f462fbce325f30c8ab19a4d1c6c69552629cd3168b36242c606838ec06

**L6 / state**

Keep the last seven raw bits because appending one more completes the next window. The last bit and remaining count determine the previous binary decision. Keep confirmation progress only when needed and saturate quiet at twelve. An empty history has a separate sentinel. Additional wire values would require another state key.

**L14 / advance**

Run a shortest representative plus one new bit from an empty evaluator. Project its state and visible output. For a fixed appended bit, mode and remaining reconstruct all varying decision fields in this workload. Explicitly retaining delay and event prevents the projection from hiding the distinguishing pair.

**L23 / graph**

Assign an integer to each previously unseen state and explore both possible successors. Indexing the list from the beginning implements a breadth-first traversal. A representative word reconstructs a state through the public interface, avoiding dependence on object serialization.

**L41 / certificate**

Start from the set of every reachable state. Apply a common input to each member, count ambiguous outputs, then group equal successor sets and add their multiplicities. Singletons can be dropped only after checking the latest output. The resulting curve records all word lengths through twenty.

```python
"""An exhaustive finite-state check on the binary memory subalphabet."""

from handoff import WINDOW, Replica, TrialError, fixture


def state(engine):
    """Normalize only fields irrelevant to the next fixed-policy binary step."""
    tail = tuple(engine.recent[-7:])
    remaining = engine.previous['remaining'] if engine.previous else -1
    progress = engine.clear if engine.needs_confirmation else 0
    return tail, remaining, engine.needs_confirmation, progress, min(12, engine.quiet)


def advance(word):
    machine = Replica()
    for row in fixture(word):
        reply = machine.feed(row)
    decision = reply['decision']
    output = (decision['mode'], decision['remaining'], reply['event'], reply['delay'])
    return state(machine.engine), output


def graph():
    """Reachability by shortest representative, with no saved Python objects."""
    numbers = {state(Replica().engine): 0}
    representatives = ['']
    edges = []
    while len(edges) < len(representatives):
        word = representatives[len(edges)]
        row = []
        for bit in ('0', '1'):
            successor, result = advance(word + bit)
            if successor not in numbers:
                numbers[successor] = len(numbers)
                representatives.append(word + bit)
            row.append((numbers[successor], result))
        edges.append(row)
    return edges


def certificate():
    """Propagate sets of possible states for every common suffix in parallel."""
    edges = graph()
    pending = {tuple(range(len(edges))): 1}
    curve = []
    for length in range(1, WINDOW + 1):
        following = {}
        ambiguous = 0
        for group, multiplicity in pending.items():
            for bit in (0, 1):
                reach = set()
                visible = set()
                for origin in group:
                    successor, output = edges[origin][bit]
                    reach.add(successor)
                    visible.add(output)
                if len(visible) > 1:
                    ambiguous += multiplicity
                if len(reach) > 1:
                    key = tuple(sorted(reach))
                    following[key] = following.get(key, 0) + multiplicity
        curve.append([length, 2 ** length, ambiguous, sum(following.values())])
        pending = following
    if curve[-1][2:] != [0, 0] or curve[-2][2] == 0:
        raise TrialError('proposed synchronization bound changed')
    return {'reachable_states': len(edges), 'columns': ['length', 'suffixes',
            'different_last_outputs', 'different_successor_states'], 'rows': curve}
```

## Appendix 06 / research/test_model.py

The tests try to invalidate the contract. Each case uses explicit inputs and ordinary assertions. The two defective replicas provide failures that are independent of the intervention wrapper. This avoids evaluating the error handler only on faults that it was designed to schedule.

SHA-256  63f53568dca4e77c4e1d8c90dbfacc2d9c73ef9598c1d7db7b2bf14ae8ac1c5f

**L10 / Refusing**

Model a participant that never provides an answer. Substituting the same fault on different sides of the handoff tests whether the controller distinguishes their responsibilities.

**L11 / Refusing.feed**

Raise Unavailable immediately. No output may be selected from this participant, even if the uninterrupted control could compute an answer by itself.

**L15 / Shifted**

Represent a functioning evaluator whose answers carry the wrong label. This isolates an ordering error from a policy error.

**L16 / Shifted.feed**

Compute the correct response, then increment its sequence number. A controller checking only the decision would miss the broken association between input and output.

**L21 / ModelTests**

Group the model's falsification cases for the standard Python and optional Skulpt runners. The test names are also the JavaScript driver's discovery mechanism.

**L22 / ModelTests.test_four_distinguishing_suffixes**

Construct all four nineteen-symbol endings with two possible preceding bits. Verify matching decisions and events and the precise delay pair. Together with the finite count this identifies every ambiguous ending for the binary model.

**L32 / ModelTests.test_change_log_omits_stable_polls**

Compare five and thirteen stable readings. Their recorded change events match while the polling delay differs. This test rules out using only a change journal as a substitute for a replay buffer.

**L38 / ModelTests.test_reset_and_other_wires**

Perturb sleep, expiry, boot and individual non-memory signals, then compare several suffix replays with the uninterrupted remainder. These examples exercise the general proof's assumptions beyond the binary state graph. They are finite cases.

**L57 / ModelTests.test_missing_duplicate_overlong_or_invalid_inputs**

Truncate, duplicate, shift and extend traces. Also try invalid cuts, a boolean index, an invalid wake flag, expired lifetime and incomplete facts. The required exceptions protect the denominator of every coverage result.

**L70 / ModelTests.test_strict_reply_validation**

Try a missing reply, boolean integer substitutes, an altered delay and an unexpected field. The response contract must detect each of these even when a loose comparison could appear successful.

**L77 / ModelTests.test_old_path_failure_stops_publication**

Use both defective workers as originals. An empty progress log demonstrates that no unchecked answer is published before the terminal error.

**L84 / ModelTests.test_unplanned_failure_is_recorded_as_failure**

Use the defective workers as replacements during a nominal trial. Every output should still be supplied by the original. The trial itself must fail because transfer was the requested result.

**L91 / ModelTests.test_routing_and_replay_bounds**

Check the full ordered index sequence, exact reply count during replay and the cold control at the nominal boundary in all four conditions. Interruption at the cut prevents the twentieth replay reply.

```python
"""Checks for the state and routing claims. Run through reproduce.py."""

import unittest

from handoff import COUNT, CUT, FAULTS, WINDOW, Replica, TrialError, Unavailable
from handoff import exercise, fixture, identical, trial, workload
from study01 import MemoryWorker, evaluate


class Refusing(Replica):
    def feed(self, row):
        raise Unavailable('no reply')


class Shifted(Replica):
    def feed(self, row):
        reply = super().feed(row)
        return dict(reply, seq=reply['seq'] + 1)


class ModelTests(unittest.TestCase):
    def test_four_distinguishing_suffixes(self):
        for run in range(1, 5):
            suffix = '1' * run + '0' * (5 - run) + '1' * 14
            left = evaluate(fixture('0' + suffix))[-1]
            right = evaluate(fixture('1' + suffix))[-1]
            self.assertEqual(len(suffix), 19)
            self.assertEqual(left['decision'], right['decision'])
            self.assertEqual(left['event'], right['event'])
            self.assertEqual([left['delay'], right['delay']], [60, 120])

    def test_change_log_omits_stable_polls(self):
        short = evaluate(fixture('1' * 5))
        long = evaluate(fixture('1' * 13))
        self.assertEqual([x for x in short if x['event']], [x for x in long if x['event']])
        self.assertEqual([short[-1]['delay'], long[-1]['delay']], [60, 120])

    def test_reset_and_other_wires(self):
        for change in ('wake', 'expiry', 'boot', 'guardian', 'storage', 'power', 'system', 'kernel'):
            rows = workload()
            if change == 'wake':
                rows[13]['resumed'] = True
            elif change == 'expiry':
                rows[12]['expires'] = rows[13]['at']
            elif change == 'boot':
                for row in rows[13:]:
                    row['boot'] = 2
            else:
                name = 'security-guardian' if change == 'guardian' else change
                rows[13]['facts'][name] = 'unknown'
            baseline = evaluate(rows)
            for cut in (19, 20, 21, 24, 27, 30):
                start = max(0, cut - WINDOW)
                replayed = evaluate(rows[start:])
                self.assertEqual(replayed[cut - start - 1:], baseline[cut - 1:])

    def test_missing_duplicate_overlong_or_invalid_inputs(self):
        rows = workload()
        for broken in (rows[:-1], rows[1:], rows + [rows[-1]], [rows[0]] + rows):
            self.assertRaises(TrialError, exercise, broken, Replica(), Replica())
        for cut in (0, True, COUNT - 1):
            self.assertRaises(ValueError, exercise, rows, Replica(), Replica(), cut)
        for bad in (dict(rows[0], resumed=1), dict(rows[0], facts={}),
                    dict(rows[0], expires=0), dict(rows[0], seq=True)):
            self.assertRaises(ValueError, Replica().feed, bad)
        worker = Replica()
        worker.feed(rows[0])
        self.assertRaises(ValueError, worker.feed, rows[0])

    def test_strict_reply_validation(self):
        ref = evaluate(fixture('1'))[0]
        wrong = dict(ref['decision'], remaining=False)
        for response in (None, {}, dict(ref, seq=True), dict(ref, decision=wrong),
                         dict(ref, delay=31), dict(ref, extra=None)):
            self.assertFalse(identical(response, ref))

    def test_old_path_failure_stops_publication(self):
        for original in (Refusing(), Shifted()):
            log = []
            self.assertRaises(TrialError, exercise, workload(), original, Replica(), CUT,
                              lambda n, owner, issue: log.append(n))
            self.assertEqual(log, [])

    def test_unplanned_failure_is_recorded_as_failure(self):
        for candidate in (Refusing(), Shifted()):
            report = trial(workload(), Replica(), candidate)
            self.assertFalse(report['passed'])
            self.assertEqual(report['replacement_outputs'], 0)
            self.assertEqual(report['published'], COUNT)

    def test_routing_and_replay_bounds(self):
        for fault in FAULTS:
            result = trial(workload(), Replica(), MemoryWorker(), CUT, fault)
            self.assertTrue(result['passed'])
            self.assertEqual(result['replay_replies'], WINDOW - int(fault == 'before-cut'))
            self.assertEqual(result['cold_differences'], 3)
            self.assertEqual([row['seq'] for row in result['trace']], list(range(1, COUNT + 1)))
```

## Appendix 07 / console_core/observations.py

These existing adapters supply the optional live stream. They were not used to obtain the published binary results. They reduce operating-system readings to the six categorical facts that the decision engine understands. The low-memory and root-storage thresholds are local policy settings.

SHA-256  943572c23026555442ae44c1eff1345f239f5fa9f9836c5120f42bc6c42464b6

**L18 / systemctl**

Run the fixed system manager program with bounded time and a small environment. Handle the manager's nonzero degraded-state result separately from a failed property query. An unreadable report becomes unknown so the classifier can express missing evidence.

**L33 / service_state**

Map a restricted set of manager states into the wire vocabulary. Transitional states remain distinguishable from inactive and failed. An unrecognized value cannot be taken as confirmation of monitoring.

**L41 / guardian_state**

Parse only the defined aggregate service status and heartbeat fields. Reject missing, duplicated and malformed evidence. Findings and degraded reporting take precedence over a fresh heartbeat. Being active alone cannot demonstrate successful monitoring.

**L76 / read_text**

Read a bounded number of ASCII characters and reject overlong data. This keeps a probe from accidentally accepting a truncated value and gives other readers a uniform missing-input convention.

**L85 / power**

Collect power supply types and statuses while excluding device-local batteries. Delegate contradictory evidence to the policy helper. A partially missing device reading should not be treated as positive confirmation of external power.

**L99 / available_memory**

Read MemAvailable, require the expected unit and convert to bytes. Total installed RAM is a poor measure of immediately available capacity. Invalid data stays unavailable.

**L110 / boot_time**

Read the btime marker from procfs to distinguish two boot sessions. Zero marks missing evidence. The live frame check uses that value conservatively, and the published trace omits the raw boot marker.

**L119 / observe**

Gather manager state, the guardian assessment, kernel relation, power, available memory and root free space. The experiment calls this once per observation so competing replicas cannot disagree simply because they read a changing host at different times.

```python
"""Read a small, fixed set of system observations on GNU/Linux."""

import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from decision_engine import headroom, kernel_state, power_state
from event_matrix import FIELDS

MIB = 1024 * 1024
MIN_MEMORY = 256 * MIB
MIN_ROOT_SPACE = 2048 * MIB


def systemctl(*arguments):
    try:
        result = subprocess.run(['/usr/bin/systemctl', '--system', '--no-pager', *arguments],
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, timeout=3, check=False,
                                env={'LC_ALL': 'C', 'PATH': '/usr/bin:/bin'})
        output = result.stdout.decode('ascii').strip()
        if result.returncode < 0 or (result.returncode and
                                     (output == 'running' or 'show' in arguments)):
            return 'unknown'
        return output
    except (OSError, subprocess.TimeoutExpired, UnicodeError):
        return 'unknown'


def service_state(state):
    if state in ('inactive', 'failed'):
        return state
    if state in ('activating', 'deactivating', 'reloading', 'refreshing'):
        return 'transition'
    return 'unknown'


def guardian_state(output, now_us):
    """Use only security-guardian's aggregate notification. A live unit alone is insufficient."""
    fields = {}
    for line in output.splitlines():
        name, marker, value = line.partition('=')
        if not marker or name in fields:
            return 'unknown'
        fields[name] = value
    if fields.get('LoadState') != 'loaded':
        return 'unknown'
    active = fields.get('ActiveState')
    if active != 'active':
        return service_state(active)
    status = fields.get('StatusText', '')
    match = re.fullmatch(
        r'(Monitoring|Degraded|Starting with incomplete monitoring) \| '
        r'([0-9]{1,9}) high, ([0-9]{1,9}) review, ([0-9]{1,9}) unknown( \| .+)?', status)
    if not match:
        return 'unknown'
    state, high, review, unknown, detail = match.groups()
    if int(high):
        return 'high'
    if state != 'Monitoring' or int(unknown) or detail:
        return 'degraded'
    if int(review):
        return 'review'
    heartbeat = fields.get('WatchdogTimestampMonotonic', '')
    if not re.fullmatch(r'[0-9]{1,19}', heartbeat):
        return 'unknown'
    stamp = int(heartbeat)
    if stamp == 0 or not 0 <= now_us - stamp < 120000000:
        return 'unknown'
    return 'monitoring'


def read_text(path, limit=100):
    try:
        with path.open(encoding='ascii') as stream:
            value = stream.read(limit + 1)
        return value.strip() if len(value) <= limit else ''
    except (OSError, UnicodeError):
        return ''


def power(directory=Path('/sys/class/power_supply')):
    try:
        rows = []
        for supply in directory.iterdir():
            kind = read_text(supply / 'type')
            if read_text(supply / 'scope') == 'Device':
                continue
            field = 'status' if kind == 'Battery' else 'online'
            rows.append((kind, read_text(supply / field)))
        return power_state(rows)
    except OSError:
        return 'unknown'


def available_memory(text):
    for line in text.splitlines():
        fields = line.split()
        if fields and fields[0] == 'MemAvailable:':
            if (len(fields) == 3 and fields[2] == 'kB' and fields[1].isdigit()
                    and len(fields[1]) <= 20):
                return int(fields[1]) * 1024
            break
    return None


def boot_time():
    for line in read_text(Path('/proc/stat'), 1024 * 1024).splitlines():
        if line.startswith('btime '):
            value = line[6:].strip()
            if value.isdigit() and len(value) <= 12:
                return int(value)
    return 0


def observe(expected=None, fallback=None):
    system = systemctl('is-system-running')
    if system not in FIELDS['system']:
        system = 'unknown'
    status = systemctl('show', '--all', 'security-guardian.service',
                       '--property=LoadState,ActiveState,StatusText,WatchdogTimestampMonotonic')
    service = guardian_state(status, time.monotonic_ns() // 1000)
    memory = available_memory(read_text(Path('/proc/meminfo'), 32768))
    try:
        free = shutil.disk_usage('/').free
    except OSError:
        free = None
    return {
        'system': system,
        'kernel': kernel_state(os.uname().release, expected, fallback),
        'power': power(),
        'memory': headroom(memory, MIN_MEMORY),
        'storage': headroom(free, MIN_ROOT_SPACE),
        'security-guardian': service,
    }
```

## Appendix 08 / backend/transfer.py

This is the executable Linux procedure. The entry path selects the console modules beside a checkout or in the portable layout. The native controller uses a private socket pair for each child. No listener, external command argument, user service, guest or boot change is required. Native acceptance remains open.

SHA-256  39d8ffd80370ae506642a5e22c778590cf392c691302611b270f8a7ff7e06ba3

**L29 / send**

Encode one JSON object as ASCII and reject packets larger than 4,096 bytes or a short send. A partial message must never look like a valid shorter observation. Disallowing non-finite numbers keeps the intended wire format narrow.

**L35 / receive**

Read one packet with one extra byte of capacity so oversize input is detectable. Require a nonempty JSON object. Detailed frame and response checks remain the responsibilities of the replica and comparator.

**L45 / worker**

Duplicate descriptor zero as a local sequenced-packet socket. Feed requests to one private replica until a finish message or the bounded request limit. A separate close acknowledgement distinguishes orderly completion from a disappearing worker.

**L61 / Process**

Wrap exactly one child in a context manager. The controller can use the same feed interface in memory and across an operating-system boundary. The context also assigns responsibility for closing the channel and waiting for the child.

**L64 / Process.__init__**

Create the connected sockets, apply a timeout to the parent endpoint and launch the fixed worker program with isolated Python imports and bytecode writes disabled. Close the duplicate child endpoint in the parent, including on failed startup. Otherwise endpoint lifetime could obscure a lost peer.

**L80 / Process.__enter__**

Return the initialized participant. Using both workers in one with statement ensures that the original receives cleanup if constructing the second one fails.

**L83 / Process.feed**

Send one input and wait for its reply before the next request. A transport or decoding failure marks the worker lost. It is then inappropriate to expect a normal closing handshake.

**L91 / Process.interrupt**

Confirm the child is still running, force termination of that child only and verify the reported signal. An unrelated natural exit must not be counted as a successful controlled intervention.

**L99 / Process.__exit__**

Check the finish response and process exit on the normal path. Always close the channel and reap the child. A stalled shutdown receives a bounded wait followed by cleanup and an explicit trial failure.

**L118 / live_rows**

Read the boot marker and one host sample per frame. Compare boot-time and awake-time offsets on both sides of the probe. A detected sleep inside the sample invalidates the facts. A wake between samples requests reconfirmation. The difference threshold is one second, so this check cannot certify subsecond sleep detection.

**L141 / plan**

Return the declared signal origins, capacity, default boundary and ordered procedure. A plan request reads no host facts and creates no workers. It describes the scope a reader is about to exercise.

**L153 / run**

Choose the fixture or read-only stream, start both workers and pass the same procedure to either input source. Attach measured nanoseconds only to the native report. Keeping timing out of the canonical record makes logical reproduction independent of processor speed.

**L157 / run.timed**

Append a start timestamp after the next complete frame arrives and yield that frame. Placing the timestamp here excludes host sampling and the sleep separating observations.

**L162 / run.committed**

Replace the last start timestamp with elapsed monotonic nanoseconds once the selected output has been recorded. Invoke the progress callback afterward so time spent printing cannot inflate that step.

**L175 / display**

Present the plan or measured outcome in bounded plain text. Show rejection reason, number of replacement outputs and cold differences separately. A pass can mean successful retention when that is the required intervention outcome.

**L199 / main**

Parse only plan, trial and observe. Reject invalid boundaries and attempts to inject faults into the host observation mode. Require an ordinary account for process runs. Separate evidence mismatch from failure to finish through distinct exit codes.

**L215 / main.progress**

Report start, cut, ownership, rejection and completion milestones. The slower live mode reports each observation. Suppress progress for JSON so another program can read one complete report.

```python
"""Run Trinity's local conversion experiment on two disposable Linux workers."""

import argparse
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time

if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    core = here.parent / 'console_core'
    if not core.is_dir():
        core = here.parent / 'system-console'
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(here), str(core)]

from event_matrix import ORIGINS, current, snapshot
from handoff import COUNT, CUT, FAULTS, WINDOW, Replica, TrialError, Unavailable
from handoff import observation, trial, workload

LIMIT = 4096
TIMEOUT = 5


def send(channel, value):
    data = json.dumps(value, separators=(',', ':'), allow_nan=False).encode('ascii')
    if len(data) > LIMIT or channel.send(data) != len(data):
        raise Unavailable('invalid local packet size')


def receive(channel):
    data = channel.recv(LIMIT + 1)
    if not data or len(data) > LIMIT:
        raise Unavailable('missing or oversized local packet')
    value = json.loads(data.decode('ascii'))
    if not isinstance(value, dict):
        raise Unavailable('invalid local reply')
    return value


def worker():
    """Descriptor zero is one endpoint of a private socket pair."""
    replica = Replica()
    try:
        with socket.fromfd(0, socket.AF_UNIX, socket.SOCK_SEQPACKET) as channel:
            for _ in range(COUNT + 1):
                message = receive(channel)
                if message == {'finish': True}:
                    send(channel, {'closed': True})
                    return 0
                send(channel, replica.feed(message))
    except (Unavailable, OSError, TypeError, ValueError, RecursionError):
        return 2
    return 2


class Process:
    """One request and one reply at a time. Never start an installed service."""

    def __init__(self):
        self.interrupted = False
        self.lost = False
        self.channel, child = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        try:
            self.channel.settimeout(TIMEOUT)
            self.process = subprocess.Popen(
                [sys.executable, '-I', '-B', str(Path(__file__).resolve()), '--worker'],
                stdin=child, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                close_fds=True, env={'PATH': '/usr/bin:/bin', 'LC_ALL': 'C'})
        except BaseException:
            self.channel.close()
            raise
        finally:
            child.close()

    def __enter__(self):
        return self

    def feed(self, row):
        try:
            send(self.channel, row)
            return receive(self.channel)
        except (OSError, ValueError, RecursionError, Unavailable) as error:
            self.lost = True
            raise Unavailable('lost local worker') from error

    def interrupt(self):
        if self.process.poll() is not None:
            raise TrialError('worker exited before intervention')
        self.process.kill()
        if self.process.wait(timeout=TIMEOUT) != -signal.SIGKILL:
            raise TrialError('worker interruption unconfirmed')
        self.interrupted = True

    def __exit__(self, error, *args):
        clean = not (error or self.interrupted or self.lost)
        try:
            if clean and self.feed({'finish': True}) != {'closed': True}:
                raise TrialError('worker did not confirm closure')
        except Unavailable as failure:
            raise TrialError('worker lost during shutdown') from failure
        finally:
            self.channel.close()
            try:
                status = self.process.wait(timeout=TIMEOUT)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=TIMEOUT)
                raise TrialError('worker did not finish on close')
        if clean and status != 0:
            raise TrialError('unexpected worker exit')


def live_rows():
    """Read one stream for all replicas. No application data or journal access."""
    from observations import boot_time, observe

    clock = time.CLOCK_BOOTTIME
    offset = time.clock_gettime(clock) - time.monotonic()
    for number in range(1, COUNT + 1):
        if number > 1:
            time.sleep(5)
        before = time.clock_gettime(clock) - time.monotonic()
        boot = boot_time()
        start = int(time.clock_gettime(clock))
        data = observe()
        end = int(time.clock_gettime(clock))
        after = time.clock_gettime(clock) - time.monotonic()
        interrupted = abs(after - before) >= 1.0
        resumed = interrupted or abs(before - offset) >= 1.0
        offset = after
        row = observation(number, data, boot, start, 60, resumed)
        row['facts'] = snapshot({}) if interrupted else current(row, boot, end)
        yield row


def plan():
    return {'study': 'handoff-01', 'scope': 'disposable decision workers',
            'installed_services_changed': False, 'observations': COUNT,
            'default_cut': CUT, 'replay_limit': WINDOW, 'inputs': ORIGINS,
            'procedure': ['observe once', 'check original against uninterrupted control',
                          'replay the input suffix in the replacement',
                          'compare decision, event, delay and sequence at the cut',
                          'route matching replies and keep the original current',
                          'return to the original on a missing or divergent reply',
                          'verify output coverage and close both workers']}


def run(live, cut, fault, progress=None):
    latency = []
    rows = live_rows() if live else workload()

    def timed():
        for row in rows:
            latency.append(time.monotonic_ns())
            yield row

    def committed(number, owner, rejection):
        latency[-1] = time.monotonic_ns() - latency[-1]
        if progress:
            progress(number, owner, rejection)

    with Process() as original, Process() as replacement:
        report = trial(timed(), original, replacement, cut, fault, committed)
    report.update(study='handoff-01', transport='unix-seqpacket',
                  input='host-observations' if live else 'fixture',
                  installed_services_changed=False, step_ns=latency)
    return report


def display(report):
    if 'procedure' in report:
        print('Trinity   HANDOFF 01   plan only')
        print('Target          ' + report['scope'])
        print('Observations    %d     cut %d     replay at most %d' %
              (report['observations'], report['default_cut'], report['replay_limit']))
        for wire, origin in report['inputs'].items():
            print('  %-20s <- %s' % (wire, origin))
        for i, operation in enumerate(report['procedure'], 1):
            print('%02d   %s' % (i, operation))
        print('Use convert trial for the isolated experiment.')
    else:
        print('Result          %s    %s' % ('PASS' if report['passed'] else 'FAIL',
                                           report['outcome']))
        print('Published       %d of %d    replacement %d' %
              (report['published'], COUNT, report['replacement_outputs']))
        print('Cold restart    %d differing outputs from cut onward' % report['cold_differences'])
        print('Cut step        %.3f ms including replay' %
              (report['step_ns'][report['cut'] - 1] / 1000000))
        if report['rejection']:
            print('Return reason   %s at %d' % (report['rejection']['reason'], report['rejection']['seq']))
    print('Research only. No installed service is replaced.')


def main(argv):
    parser = argparse.ArgumentParser(prog='trinityctl convert', description=__doc__,
                                     allow_abbrev=False)
    parser.add_argument('action', choices=('plan', 'trial', 'observe'), nargs='?', default='plan')
    parser.add_argument('--cut', type=int, help='last original observation, 1 through 30')
    parser.add_argument('--fault', choices=FAULTS, help='intervention in the synthetic trial')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    if args.action == 'plan' and args.cut is not None:
        parser.error('a cut requires trial or observe')
    if args.fault is not None and args.action != 'trial':
        parser.error('fault injection is limited to the synthetic trial')
    cut = CUT if args.cut is None else args.cut
    if not 1 <= cut <= COUNT - 2:
        parser.error('cut must be between 1 and 30')

    def progress(number, owner, rejection):
        if not args.json and (args.action == 'observe' or number in (1, cut, cut + 1, COUNT)
                              or (rejection and rejection['seq'] == number)):
            print('[%02d/%02d]  published by %s' % (number, COUNT, owner), flush=True)

    if args.action == 'plan':
        report = plan()
    else:
        if os.geteuid() == 0 or os.geteuid() != os.getuid() or os.getgid() != os.getegid():
            parser.error('run this experiment under an ordinary login account')
        if not args.json:
            print('Trinity   HANDOFF 01   two disposable workers   ' + args.action, flush=True)
        try:
            report = run(args.action == 'observe', cut, args.fault or 'none', progress)
        except (OSError, ValueError, TrialError, subprocess.SubprocessError) as error:
            message = str(error) if isinstance(error, TrialError) else 'local worker or input unavailable'
            print('HOLD   ' + message, file=sys.stderr)
            return 2
    if args.json:
        print(json.dumps(report, sort_keys=True))
    else:
        display(report)
    return 0 if report.get('passed', True) else 1


if __name__ == '__main__':
    try:
        if sys.argv[1:] == ['--worker']:
            sys.exit(worker())
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(130)
```

## Appendix 09 / research/test_transport.py

These checks are intended for GNU/Linux. The observation test substitutes synthetic clocks and system readings. The child test is limited to the participant created inside the test and skips privileged execution. No passing native result is recorded in this edition.

SHA-256  13038829e8d4707227137f4cf61eb4c407c0f8893b3b8d3d920bca8781e0edfc

**L19 / TransportTests**

Keep the operating-system tests separate from the mathematical checks. This prevents a model run in a restricted environment from reporting that a real socket or child was exercised.

**L20 / TransportTests.test_packet_boundaries**

Round-trip two frames and try an oversized send, a non-object and an oversized receive. A bounded receive that accepts truncation would make incomplete data difficult to detect.

**L34 / TransportTests.test_live_stream_uses_one_sample_per_step_and_discards_spanning_sleep**

Advance the simulated boot clock during a probe while leaving awake time fixed. Verify that the first frame becomes unknown and carries a wake marker, later samples remain fresh and the observer runs exactly once per position.

**L53 / TransportTests.test_close_and_reap**

Check a successful reply and a normal exit. Then interrupt a second child and verify a subsequent request fails. Both contexts must release their processes before the test returns.

**L63 / TransportTests.test_plan_and_rejected_actions**

Launch the standalone entry with a harmless plan and invalid argument combinations. The experiment exposes no system-install action. Parsing errors must surface before a worker or live observation starts.

```python
"""Linux transport checks. All live observations below are mocked."""

import os
from pathlib import Path
import socket
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / name) for name in ('backend', 'console_core')]

import observations
import transfer
from handoff import COUNT, GOOD, Unavailable, workload


class TransportTests(unittest.TestCase):
    def test_packet_boundaries(self):
        left, right = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        with left, right:
            left.settimeout(2)
            right.settimeout(2)
            for data in workload()[:2]:
                transfer.send(left, data)
                self.assertEqual(transfer.receive(right), data)
            self.assertRaises(Unavailable, transfer.send, left, {'x': 'a' * transfer.LIMIT})
            left.send(b'[]')
            self.assertRaises(Unavailable, transfer.receive, right)
            left.send(b' ' * (transfer.LIMIT + 1))
            self.assertRaises(Unavailable, transfer.receive, right)

    def test_live_stream_uses_one_sample_per_step_and_discards_spanning_sleep(self):
        times = [0]
        awake = [0]
        for n in range(COUNT):
            base = 5 * n + (20 if n > 0 else 0)
            awake.extend([5 * n, 5 * n])
            times.extend([base, base, base + 20, base + 20] if n == 0 else [base] * 4)
        with patch.object(observations, 'boot_time', return_value=20), \
                patch.object(observations, 'observe', return_value=GOOD) as read, \
                patch.object(transfer.time, 'sleep'), \
                patch.object(transfer.time, 'monotonic', side_effect=awake), \
                patch.object(transfer.time, 'clock_gettime', side_effect=times):
            rows = list(transfer.live_rows())
        self.assertEqual(read.call_count, COUNT)
        self.assertTrue(rows[0]['resumed'])
        self.assertEqual(set(rows[0]['facts'].values()), {'unknown'})
        self.assertEqual(rows[-1]['facts'], GOOD)
        self.assertFalse(any(row['resumed'] for row in rows[1:]))

    @unittest.skipIf(os.geteuid() == 0, 'native workers use a regular test account')
    def test_close_and_reap(self):
        with transfer.Process() as participant:
            self.assertEqual(participant.feed(workload()[0])['seq'], 1)
        self.assertEqual(participant.process.returncode, 0)
        with transfer.Process() as participant:
            participant.interrupt()
            self.assertRaises(Unavailable, participant.feed, workload()[0])
        self.assertIsNotNone(participant.process.returncode)

    def test_plan_and_rejected_actions(self):
        for args, code in ((['plan'], 0), (['plan', '--cut', '1'], 2),
                           (['trial', '--cut', '31'], 2), (['observe', '--fault', 'before-cut'], 2),
                           (['install'], 2), (['--system'], 2)):
            result = subprocess.run([sys.executable, '-I', '-B', ROOT / 'backend/transfer.py',
                                     *args], capture_output=True, timeout=15)
            self.assertEqual(result.returncode, code, result.stderr)


if __name__ == '__main__':
    unittest.main()
```

## Appendix 10 / research/reproduce.py

The independent command-line entry for replication resolves a fixed source layout and runs the model checks before any optional Linux action. It writes no expectation files. Its JSON output can be saved separately by the operator.

SHA-256  20ac626b408a66a88aaf4b99ea4be2b972be1e8bf35474749836226e075fd94c

**L22 / regenerate**

Recompute the campaign and finite-state certificate, then run the separate identity counterexample. Canonical JSON uses sorted keys, compact separators and a single final line feed. Check both records byte for byte and expose both digests. The expected files are never refreshed during a test.

**L36 / validate_native**

Compare the native result at the default cut with the frozen model row and rejection record. Check that the process run delivered one nonnegative timing per observation. Matching timing values across machines is deliberately unnecessary.

**L51 / native_runs**

Check the platform and account, then request each declared intervention with synthetic inputs. Explicit selection of this path keeps the platform-independent study reproducible without service or host access.

**L66 / main**

Run the test class, reject an empty or failed suite and check the frozen evidence. The optional native run follows those checks. Report the interpreter and digest so two readers can identify differences in their replication environments.

```python
"""Compare study 01 to its frozen evidence. Native workers are opt-in."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / name) for name in ('research', 'backend', 'console_core')]

from finite import certificate
from identity import experiment
from handoff import COUNT, CUT, FAULTS, TrialError
from study01 import evidence
from test_model import ModelTests


def regenerate():
    data = evidence()
    data['certificate'] = certificate()
    encoded = json.dumps(data, sort_keys=True, separators=(',', ':')) + '\n'
    frozen = (ROOT / 'research/evidence.json').read_bytes()
    if encoded.encode('ascii') != frozen:
        raise TrialError('model output differs from research/evidence.json')
    counterexample = json.dumps(experiment(), sort_keys=True, separators=(',', ':')) + '\n'
    reference = (ROOT / 'research/identity.json').read_bytes()
    if counterexample.encode('ascii') != reference:
        raise TrialError('identity control differs from research/identity.json')
    return data, hashlib.sha256(frozen).hexdigest(), hashlib.sha256(reference).hexdigest()


def validate_native(report, data):
    fault = report['fault']
    records = data['campaign']['rows']
    expected = next(row for row in records if row[:2] == [CUT, fault])
    owners = ''.join({'original': 'A', 'replacement': 'B'}[row['owner']]
                     for row in report['trace'])
    actual = [CUT, fault, report['outcome'], report['replay_replies'],
              report['cold_differences'], owners]
    if (not report['passed'] or actual != expected or report['cut'] != CUT
            or report['published'] != COUNT or len(report['step_ns']) != COUNT
            or any(type(n) is not int or n < 0 for n in report['step_ns'])
            or report['rejection'] != data['campaign']['default_rejections'][fault]):
        raise TrialError('native report differs from the model')


def native_runs(data, verbose):
    from transfer import run
    if (sys.platform != 'linux' or os.geteuid() == 0 or os.getuid() != os.geteuid()
            or os.getgid() != os.getegid()):
        raise TrialError('use an ordinary GNU/Linux account for native trials')
    results = []
    for fault in FAULTS:
        if verbose:
            print('Native intervention    ' + fault, flush=True)
        report = run(False, CUT, fault)
        validate_native(report, data)
        results.append(report)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--native', action='store_true', help='also run two disposable Linux workers')
    parser.add_argument('--json', action='store_true', help='include native traces when requested')
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ModelTests)
    result = unittest.TextTestRunner(verbosity=0 if args.json else 2).run(suite)
    if not result.wasSuccessful() or not result.testsRun:
        return 1
    if not args.json:
        print('Recomputing the observations, interventions and state graph...', flush=True)
    data, digest, identity_digest = regenerate()
    native = native_runs(data, not args.json) if args.native else []
    outcome = {'study': data['study'], 'sha256': digest, 'tests': result.testsRun,
               'identity_sha256': identity_digest, 'interpreter': sys.version.split()[0],
               'evidence_match': True, 'native': native}
    if args.json:
        print(json.dumps(outcome, sort_keys=True))
    else:
        print('Evidence matched    ' + digest)
        print('Identity matched    ' + identity_digest)
        print('Native trials       ' + (str(len(native)) if args.native else 'not requested'))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, TrialError) as error:
        print('Replication stopped    ' + str(error), file=sys.stderr)
        sys.exit(1)
```

## Appendix 11 / research/replay.js

The alternate runtime loads precisely six Python modules as source strings. Its Node.js entry reads the reviewed checkout and a separately provided Skulpt distribution. The measurement environment supplied the same sources directly to replay. No Linux runner is imported in this path.

SHA-256  66e43302106bad5c5631f40273380041f0fe6f287401a206ca73584ca2088a59

**L4 / replay**

Add the unchanged study modules to the interpreter's standard library view. Discover the model tests, check each assertion counter and execute both evidence producers. Compare canonical bytes with the frozen JSON. An exception, empty test set or difference terminates the check.

**L13 / config.read**

The interpreter asks for a module by its virtual path. Look up the prepared strings and fail on an absent path. The interpreter does not fall through to unrecorded local sources.

**L17 / config.output**

Accumulate the interpreter's text fragments in order. Parsing the complete output as JSON will also expose stray diagnostics mixed into the data.

**L31 / ordered**

Recursively sort object keys without reordering arrays. A different key iteration order in two interpreters is immaterial to the result. The order of observations and output owners is part of the evidence and must be preserved.

**L43 / read**

Read UTF-8 text from the named source path in the Node.js command. The caller supplies a fixed file list so both the embedded study and the checkout run the same modules.

```javascript
"use strict";

// Optional replication under Skulpt. Standard CPython uses reproduce.py.
async function replay(Sk, standard, sources, expected) {
    const modules = Object.assign({}, standard);
    for (const [name, source] of Object.entries(sources)) {
        modules["src/lib/" + name] = source;
    }
    let output = "";
    Sk.configure({
        __future__: Sk.python3,
        execLimit: 300000,
        read(name) {
            if (typeof modules[name] !== "string") throw new Error("Missing module " + name);
            return modules[name];
        },
        output(chunk) { output += chunk; }
    });
    const names = [...sources["test_model.py"].matchAll(/^    def (test_\w+)\(self\):/gm)];
    if (names.length === 0) throw new Error("No model tests");
    const lines = ["import json", "from test_model import ModelTests"];
    for (const [, name] of names) {
        lines.push("test = ModelTests()", "test." + name + "()",
                   "assert test.assertFailed == 0, '" + name + "'");
    }
    lines.push("from study01 import evidence", "from finite import certificate",
               "result = evidence()", "result['certificate'] = certificate()",
               "print(json.dumps(result))");
    await Sk.misceval.asyncToPromise(() =>
        Sk.importMainWithBody("replication", false, lines.join("\n") + "\n", true));
    const ordered = value => {
        if (Array.isArray(value)) return value.map(ordered);
        if (value === null || typeof value !== "object") return value;
        return Object.fromEntries(Object.keys(value).sort().map(k => [k, ordered(value[k])]));
    };
    const bytes = JSON.stringify(ordered(JSON.parse(output))) + "\n";
    if (bytes !== expected) throw new Error("The evidence differs");
    return {tests: names.length, bytes: bytes.length, match: true};
}

if (typeof module !== "undefined" && require.main === module) {
    const fs = require("fs");
    const read = name => fs.readFileSync(name, "utf8");
    const Sk = require("skulpt");
    const sources = {};
    for (const name of ["console_core/event_matrix.py", "console_core/decision_engine.py",
                        "backend/handoff.py", "research/study01.py", "research/finite.py",
                        "research/test_model.py"]) {
        sources[name.split("/").pop()] = read(name);
    }
    replay(Sk, Sk.builtinFiles.files, sources, read("research/evidence.json"))
        .then(result => console.log(JSON.stringify(result)))
        .catch(error => { console.error(String(error)); process.exitCode = 1; });
}
```

## Appendix 12 / research/unpack.py

This companion reads the edition's bounded, uncompressed PDF structure and the hexadecimal attachment streams. FILES is the fixed research kit. HEADER locates records prepared by this book builder. The format is specific to this edition.

SHA-256  b8ed80fd6176b359374f37895d9e58c4eba26b4ce52967197defac7098b7e412

**L37 / kit**

Reject unexpected names, repeated records, mismatched lengths, incorrect hashes and an incomplete set before returning any files. Each attachment is decoded from its own stream. The comparison detects drift within the edition. Authenticity still depends on independent provenance.

**L57 / main**

Read a bounded PDF. Either compare every file with its source in the checkout or create a private new destination and write each file with exclusive creation. A directory conflict stops extraction. The extractor never executes the contents.

```python
"""Verify or extract the exact research kit embedded in The Living System."""

import argparse
import hashlib
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
BOOK = ROOT / 'research/the-living-system.pdf'
FILES = (
    'console_core/event_matrix.py',
    'console_core/decision_engine.py',
    'backend/handoff.py',
    'research/study01.py',
    'research/finite.py',
    'research/test_model.py',
    'console_core/observations.py',
    'backend/transfer.py',
    'research/test_transport.py',
    'research/reproduce.py',
    'research/replay.js',
    'research/unpack.py',
    'research/book.js',
    'research/identity.py',
    'research/audit.js',
    'research/manuscript.md',
    'research/notes.json',
    'research/evidence.json',
    'research/identity.json',
    'LICENSE',
)
HEADER = re.compile(rb'^%TRINITY01 ([A-Za-z0-9_./-]+) ([0-9]{1,7}) ([0-9a-f]{64})$',
                    re.MULTILINE)


def kit(data):
    if len(data) > 4000000 or not data.startswith(b'%PDF-1.'):
        raise ValueError('expected the study 01 PDF')
    files = {}
    for entry in HEADER.finditer(data):
        name = entry[1].decode('ascii')
        if name not in FILES or name in files:
            raise ValueError('unexpected or repeated attachment')
        start = data.index(b'\nstream\n', entry.end(), entry.end() + 256) + 8
        stop = data.index(b'>\nendstream', start)
        content = bytes.fromhex(data[start:stop].decode('ascii'))
        if (len(content) != int(entry[2]) or
                hashlib.sha256(content).hexdigest() != entry[3].decode('ascii')):
            raise ValueError('attachment differs from its record')
        files[name] = content
    if set(files) != set(FILES):
        raise ValueError('incomplete study')
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--book', type=Path, default=BOOK)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true', help='compare the checkout to the PDF')
    mode.add_argument('--into', type=Path, help='create a new directory for the study kit')
    args = parser.parse_args()
    with args.book.open('rb') as stream:
        files = kit(stream.read(4000001))
    if args.check:
        for name in FILES:
            if files[name] != (ROOT / name).read_bytes():
                raise ValueError('book needs rebuilding for ' + name)
    else:
        args.into.mkdir(mode=0o700)
        for name in FILES:
            target = args.into / name
            target.parent.mkdir(exist_ok=True)
            with target.open('xb') as output:
                output.write(files[name])
    print('Verified %d files. No research code was executed.' % len(files))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        print('Book check failed    ' + str(error), file=sys.stderr)
        sys.exit(1)
```

## Appendix 13 / research/book.js

LISTINGS sets the reading order. ASSETS adds the manuscript, notes, evidence and license. The builder uses standard PDF fonts, geometric drawing commands and ASCII bytes so file offsets can be reproduced without a layout service. The final command block reads the kit and either writes both editions or checks them without writing.

SHA-256  a9e8d88ed4df59ff470379d0f68f2c0c1203425c68327aa561a7643aec4062c3

**L33 / insist**

Stop the build when a named invariant fails. A missing note, an unfilled PDF object or unreadably small type must be visible to the editor before distribution.

**L37 / label**

Give chapter, figure and appendix numbers the same two-digit form. This keeps entries aligned without assigning manual page numbers.

**L41 / escapePDF**

Escape parentheses and backslashes in literal strings. Code listings contain all three characters, and leaving them untouched would change how a PDF reader parses the page.

**L45 / symbols**

Scan the particular source conventions used in this edition. Python indentation supplies the class or enclosing function for a method or nested helper. Decorators belong with their definitions. The JavaScript rules recognize named functions, assigned arrows and interpreter callbacks. The scan assumes the source conventions printed in this edition.

**L70 / catalog**

Join the source and the editorial notes by qualified name. Reject duplicates, omissions and unused entries. The next definition limits each span, so the module introduction and its sections partition the printed code. Compute the digest from the original bytes before layout.

**L92 / markdown**

Generate a second edition that can be read as plain text. Place a numbered commentary before each uninterrupted fenced listing. A reader can copy a complete module without copying page furniture or line numbers.

**L108 / width**

Estimate text width in points. Fixed-width code has a constant advance. The prose estimate uses Times letter widths and a conservative allowance for other characters. Layout is independent of the fonts installed on the build machine.

**L130 / wrap**

Accumulate words while the measured line fits. Keeping a separate wrapping rule lets page allocation use the same lines that will actually be printed.

**L144 / page**

Keep drawing commands and links separate. Links depend on final destination objects, which are assigned only after all pages have been laid out. A row count exposes empty pages.

**L148 / box**

Bound a filled rectangle to the page and convert top-down coordinates into the PDF coordinate system. The same primitive draws the rules, diagram marks and shading.

**L154 / write**

Measure the string, limit it to the available width, reject type smaller than the minimum and emit a positioned PDF text object. Keeping the text selectable lets a reader search the book for a function or test.

**L163 / section**

Record the page of a chapter or listing before adding its first line. The same record supplies navigation on the contents pages and in the reader's outline.

**L170 / room**

Reserve vertical space for the next unit. A continuation page retains the section identifier. An oversized unit fails visibly instead of silently running into the footer.

**L180 / prose**

Apply separate line heights and type for paragraphs, explanatory notes and quotations. Each call lays out a whole paragraph and reserves the corresponding space before writing it.

**L203 / block**

Preserve spaces and line breaks in commands, tables and formulas. A single shaded rectangle sets the block apart from the narrative. The unit stays together across page boundaries.

**L215 / cover**

Arrange the exact title over fixed lines and check the complete string against the manuscript. Seven columns progressively change color while a line crosses them, representing the question posed by the experiment.

**L248 / contents**

Use the section index to draw the two tables of contents and create links to actual page numbers. The second table includes the annotated sources. Overflow requires an explicit layout decision.

**L273 / ink**

Add a running identifier, page count and return link after pagination is complete. The cover is left untouched. This keeps running text out of the measured content area.

**L285 / figure**

Draw the instance histories, delay comparison, suffix counts and routes from the two evidence records. The procedure diagram is conceptual. Every plotted unit has a label or numerical scale so the underlying observations can be checked.

**L367 / chapter**

Interpret the restricted manuscript conventions for headings, code blocks, callouts, diagrams, objectives and source links. Require each block to close. References retain their destinations as link annotations.

**L431 / appendix**

Place an explanation next to its source region. Line labels refer to the original file, including blank lines. Each section starts with enough space for its note and the start of the listing so a definition can be read in context.

**L464 / stream**

Declare the exact number of data bytes in each PDF stream. Stream delimiters are outside that count. This matters for both page programs and embedded files.

**L468 / attachment**

Encode the exact source bytes as hexadecimal text in an embedded file stream. A separate comment supplies the fixed name, length and digest for the companion reader. Encoding protects embedded source syntax from interpretation as PDF structure.

**L479 / serialize**

Assign object numbers, build page references, bookmarks, external links, file specifications and the name tree. A table of byte offsets lets readers locate each object. The last check enforces the same size bound as the extractor. Fixed metadata makes identical inputs reproducible.

**L481 / add**

Append an object and return its one-based identifier. Empty slots let the builder reserve a reference before all the objects it depends on have been written.

**L482 / ref**

Format one indirect object reference with generation zero. Keeping this syntax in one place makes references to pages, bookmarks and streams uniform.

**L492 / target**

Resolve a one-based printed page number to the corresponding PDF page object and request a full-page view. Bookmarks and contents links use the same conversion.

**L543 / build**

Check the input alphabet, assemble the catalog and render both editions from one manuscript. The summary counts chapters, annotated structures and attachments. The Node.js entry supplies file access and SHA-256 while this function accepts in-memory data for an independent build.

```javascript
"use strict";

// Deterministic, offline typesetting. All byte offsets below assume ASCII.
const LISTINGS = [
    "console_core/event_matrix.py",
    "console_core/decision_engine.py",
    "backend/handoff.py",
    "research/study01.py",
    "research/finite.py",
    "research/test_model.py",
    "console_core/observations.py",
    "backend/transfer.py",
    "research/test_transport.py",
    "research/reproduce.py",
    "research/replay.js",
    "research/unpack.py",
    "research/book.js",
    "research/identity.py",
    "research/audit.js",
];
const ASSETS = LISTINGS.concat(["research/manuscript.md", "research/notes.json",
                                "research/evidence.json", "research/identity.json", "LICENSE"]);
const NAVY = "0.055 0.122 0.196";
const MUTED = "0.276 0.344 0.416";
const TEAL = "0.0 0.393 0.398";
const AMBER = "0.68 0.245 0.071";
const PALE = "0.92 0.955 0.957";
const LINE = "0.79 0.852 0.86";
const WHITE = "1 1 1";
const MONO = "F3";
const CODE = String.fromCharCode(96).repeat(3);

function insist(ok, message) {
    if (!ok) throw new Error(message);
}

function label(n) {
    return String(n).padStart(2, "0");
}

function escapePDF(s) {
    return String(s).replace(/[\\()]/g, c => "\\" + c);
}

function symbols(name, source) {
    const names = [];
    const parents = [];
    const lines = source.trimEnd().split("\n");
    lines.forEach((line, i) => {
        if (name.endsWith(".py")) {
            const found = /^( *)(?:class|def) (\w+)/.exec(line);
            if (!found) return;
            const depth = found[1].length;
            while (parents.length && parents[parents.length - 1].depth >= depth) parents.pop();
            parents.push({name: found[2], depth});
            let at = i;
            while (at && lines[at - 1].trimStart().startsWith("@")) at--;
            names.push({name: parents.map(p => p.name).join("."), at});
        } else {
            const f = /^(?:async )?function (\w+)\(/.exec(line);
            const arrow = /^\s*const (\w+) = (?:\w+|\([^)]*\)) =>/.exec(line);
            const method = /^\s+(read|output)\(\w+\) \{/.exec(line);
            if (f || arrow) names.push({name: (f || arrow)[1], at: i});
            if (method) names.push({name: "config." + method[1], at: i});
        }
    });
    return names;
}

function catalog(files, notes, digest) {
    insist(Object.keys(notes).length === LISTINGS.length, "unexpected annotation file");
    return LISTINGS.map((name, i) => {
        const source = files[name];
        const lines = source.trimEnd().split("\n");
        const book = notes[name];
        const groups = symbols(name, source);
        const keys = ["_", ...groups.map(g => g.name)];
        insist(new Set(keys).size === keys.length, "duplicate symbol in " + name);
        for (const key of keys) {
            insist(book && book[key] && book[key].length > 30, "missing note " + name + " " + key);
        }
        insist(Object.keys(book).every(k => keys.includes(k)), "obsolete notes in " + name);
        const sections = [{name: "_", at: 0}, ...groups];
        sections.forEach((s, k) => {
            s.end = k + 1 < sections.length ? sections[k + 1].at : lines.length;
            s.note = book[s.name];
        });
        return {name, ordinal: label(i + 1), lines, sections, sha: digest(source)};
    });
}

function markdown(files, listings) {
    const output = [files["research/manuscript.md"].trimEnd(), "", "## Source atlas", "",
        "Each entry gives the role of a structure and its first source line. " +
        "The complete listing follows the commentary. The PDF also embeds the exact files.", ""];
    for (const entry of listings) {
        const language = entry.name.endsWith(".js") ? "javascript" : "python";
        output.push("## Appendix " + entry.ordinal + " / " + entry.name, "",
                    entry.sections[0].note, "", "SHA-256  " + entry.sha, "");
        for (const s of entry.sections.slice(1)) {
            output.push("**L" + (s.at + 1) + " / " + s.name + "**", "", s.note, "");
        }
        output.push(CODE + language, files[entry.name].trimEnd(), CODE, "");
    }
    return output.join("\n");
}

function width(text, size, font) {
    if (font === MONO || font === "F5") return text.length * size * 0.6;
    const lower = [444,500,444,500,444,333,500,500,278,278,500,278,778,
                   500,500,500,500,333,389,278,500,500,722,500,500,444];
    const upper = [722,667,667,722,611,556,722,722,333,389,722,611,889,
                   722,722,556,722,667,556,611,722,722,944,722,722,611];
    let units = 0;
    for (const c of text) {
        const n = c.charCodeAt(0);
        if (font === "F2") {
            if (n >= 97 && n <= 122) units += lower[n - 97];
            else if (n >= 65 && n <= 90) units += upper[n - 65];
            else if (" ,.'".includes(c)) units += 260;
            else units += 510;
        } else {
            units += " .,:;ijl'".includes(c) ? 320 : ("mwMW@%".includes(c) ? 970 :
                     ("ABCDEFGHIJKLMNOPQRSTUVWXYZ".includes(c) ? 755 : 612));
        }
    }
    return size * units / 1000;
}

function wrap(text, size, font, available) {
    const result = [];
    let current = "";
    for (const word of text.split(/\s+/)) {
        const trial = current ? current + " " + word : word;
        if (current && width(trial, size, font) > available) {
            result.push(current);
            current = word;
        } else current = trial;
    }
    if (current) result.push(current);
    return result;
}

function page(tag) {
    return {tag, commands: [], links: [], rows: 0};
}

function box(p, x, y, w, h, color) {
    insist(x >= 0 && y >= 0 && x + w <= 612 && y + h <= 792, "rectangle bounds");
    const rect = [x, 792 - y - h, w, h].map(n => Number(n.toFixed(2)));
    p.commands.push(color + " rg " + rect.join(" ") + " re f");
}

function write(p, x, y, text, size = 11, font = "F1", color = NAVY, max = 564 - x) {
    if (!text) return;
    const scale = Math.min(size, Math.floor(max * 100 / width(text, 1, font)) / 100);
    insist(y > 0 && y < 792 && x >= 0 && scale >= 6.6, "text bounds " + text.slice(0, 65));
    p.commands.push(color + " rg BT /" + font + " " + scale + " Tf " + x + " " +
                    (792 - y).toFixed(2) + " Td (" + escapePDF(text) + ") Tj ET");
    p.rows++;
}

function section(book, title, tag) {
    book.index.push({title, number: book.pages.length + 1, tag});
    book.current = page(tag);
    book.pages.push(book.current);
    book.top = 74;
}

function room(book, height) {
    if (book.top + height > 732) {
        const tag = book.current.tag;
        book.current = page(tag);
        book.pages.push(book.current);
        book.top = 67;
    }
    insist(book.top + height <= 732, "block taller than page");
}

function prose(book, text, style = "normal") {
    const note = style === "note";
    const quote = style === "quote";
    const font = quote ? "F4" : (note ? "F1" : "F2");
    const bib = style === "reference";
    const size = bib ? 11.65 : (quote ? 12 : (note ? 9.5 : 12.25));
    const step = bib ? 14.9 : (quote ? 16 : (note ? 12.6 : 15.8));
    const lines = wrap(text, size, font, quote ? 455 : (note ? 474 : 476));
    const height = lines.length * step + (quote ? 24 : (note ? 7 : 10));
    room(book, height);
    if (quote) {
        box(book.current, 58, book.top - 3, 495, height - 7, PALE);
        box(book.current, 58, book.top - 3, 3, height - 7, TEAL);
        book.top += 4;
    }
    for (const line of lines) {
        write(book.current, quote || note ? 74 : 62, book.top + size, line, size, font,
              note ? MUTED : NAVY);
        book.top += step;
    }
    book.top += quote ? 20 : (note ? 7 : 10);
}

function block(book, lines) {
    room(book, lines.length * 13 + 22);
    box(book.current, 58, book.top, 495, lines.length * 13 + 13, PALE);
    book.top += 6;
    for (const line of lines) {
        write(book.current, 70, book.top + 10, line, 9.25, MONO, NAVY, 472);
        book.top += 13;
    }
    book.top += 16;
}


function cover(title) {
    const p = page("Cover");
    const aqua = "0.416 0.86 0.81";
    const sky = "0.718 0.808 0.855";
    const gold = "0.991 0.708 0.357";
    box(p, 0, 0, 612, 792, NAVY);
    write(p, 52, 61, "FREE COMPUTATION", 11, "F4", WHITE);
    write(p, 412, 61, "SYSTEMS RESEARCH   01", 9.5, MONO, aqua);
    box(p, 52, 80, 508, 1, sky);
    write(p, 52, 128, "THE LIVING SYSTEM    /    VOLUME I", 11, MONO, aqua);
    const words = ["Trinity:", "Conversional Processing and",
                   "the Preservation of Computational",
                   "Identity Through Total",
                   "Operating System Replacement"];
    insist(words.join(" ") === title, "check cover line breaks");
    words.forEach((s, i) => write(p, 50, 212 + i * 42, s, i ? 33 : 57, i ? "F2" : "F4", WHITE, 510));
    write(p, 53, 435, "by Free Computation", 17, "F2", sky);
    for (let i = 0; i < 7; i++) {
        const x = 53 + i * 74;
        for (let n = 0; n < 7; n++) {
            box(p, x, 508 + n * 10, 62, 6, n <= i ? aqua : "0.202 0.306 0.382");
        }
        write(p, x + 25, 602, label(i + 1), 10, MONO, sky);
    }
    box(p, 53, 540, 506, 2, gold);
    write(p, 53, 638, "THE SHIP OF THESEUS EXPERIMENT", 10, "F4", aqua);
    write(p, 53, 660, "Seven stages of replacement. One continuing computation.", 14, "F2", WHITE);
    box(p, 52, 697, 508, 1, sky);
    write(p, 52, 726, "Study 01   /   The Handoff", 12, "F4", WHITE);
    write(p, 355, 726, "WORKING DRAFT   /   DEC 2026", 10, MONO, gold);
    return p;
}

function contents(book) {
    const groups = [book.index.slice(0, 15), book.index.slice(15)];
    groups.forEach((entries, i) => {
        const p = book.pages[i + 1];
        const step = Math.min(28, Math.floor(567 / entries.length));
        insist(step >= 16, "extend the contents");
        write(p, 58, 93, i ? "The Handoff and the source atlas" : "The research program", 24, "F4");
        write(p, 59, 121, "CONTENTS    " + label(i + 1) + " / 02", 10, MONO, TEAL);
        entries.forEach((entry, j) => {
            const y = 153 + step * j;
            if (entry.tag.startsWith("A")) box(p, 55, y - 12, 499, step - 1, PALE);
            write(p, 61, y, entry.tag, 9, "F5", TEAL, 35);
            write(p, 105, y, entry.title, 10.5, "F1", NAVY, 396);
            write(p, 518, y, String(entry.number).padStart(3), 10.5, "F5", NAVY);
            p.links.push({x: 55, y: y - 12, w: 499, h: step - 1, dest: entry.number});
        });
        if (!i) {
            box(p, 58, 602, 494, 1, LINE);
            write(p, 60, 635, "HOW TO READ THIS EDITION", 10, MONO, TEAL);
            write(p, 60, 661, "Study 01 reports model results. The full experiment is proposed.", 13, "F2");
            write(p, 60, 682, "The source atlas explains each file. The PDF includes the kit.", 13, "F2");
        }
    });
}

function ink(p, n, total) {
    box(p, 55, 46, 500, 0.8, LINE);
    box(p, 55, 748, 500, 0.8, LINE);
    write(p, 56, 35, "TRINITY    /    THE LIVING SYSTEM", 9, "F5", TEAL);
    write(p, 365, 35, p.tag, 9, MONO, MUTED, 189);
    write(p, 56, 767, "FREE COMPUTATION   /   RESEARCH DRAFT", 8.5, MONO, MUTED);
    write(p, 363, 767, "CONTENTS", 8.5, "F5", TEAL);
    write(p, 462, 767, String(n).padStart(3, "0") + "   /   " + total, 9, "F5");
    const volume = p.tag.startsWith("A") || (p.tag[0] === "C" && Number(p.tag.slice(1)) > 15);
    p.links.push({x: 357, y: 755, w: 58, h: 16, dest: volume ? 3 : 2});
}

function figure(book, name, evidence, identity) {
    const captions = {
        identity: "Same replies, different instance histories",
        witness: "Requested delay in seconds at the twentieth frame",
        curve: "Ambiguous endings by length",
        handoff: "One published result per observation",
        routing: "Which worker supplied each result at cut 24?"
    };
    const heights = {identity: 122, witness: 107, curve: 149, handoff: 122, routing: 143};
    const h = heights[name];
    insist(h, "unknown figure " + name);
    room(book, h + 12);
    const p = book.current;
    const y = book.top;
    box(p, 58, y, 496, h, PALE);
    write(p, 71, y + 17, "FIG " + label(++book.figures), 9, "F5", TEAL);
    write(p, 130, y + 17, captions[name], 10, "F4");
    if (name === "identity") {
        const series = [identity.continuous_history, identity.replay_history];
        series.forEach((rows, i) => {
            const line = y + 59 + 22 * i;
            write(p, 71, line, i ? "Restarted" : "Continuous", 10, "F1");
            rows.forEach(([n, , instance]) => {
                const x = 152 + 12 * (n - 1);
                const color = instance === 1 ? TEAL : AMBER;
                box(p, x, line - 11, 11, 14, color);
                write(p, x + 3, line - 1, String(instance), 8, "F5", WHITE);
            });
        });
        write(p, 152, y + 37, "Instance at each challenge, numbered from 1 to 32", 9, MONO, MUTED);
        write(p, 71, y + 108, "Replies agree. Each new instance replays the prefix.", 10, "F1");
    } else if (name === "witness") {
        const values = evidence.witness.rows[19].slice(7);
        values.forEach((seconds, i) => {
            const line = y + 40 + 22 * i;
            write(p, 72, line + 5, i ? "B" : "A", 10, "F5");
            box(p, 103, line - 6, 3 * seconds, 12, i ? TEAL : AMBER);
            write(p, 112 + 3 * seconds, line + 4, seconds + " s", 10, "F5");
        });
        write(p, 72, y + 92, "Inputs 2 through 20 agree. Only the initial memory reading differs.", 10, "F1");
    } else if (name === "curve") {
        evidence.certificate.rows.forEach(([n, , ambiguous, remaining]) => {
            const x = 85 + (n - 1) * 23;
            box(p, x, y + 102 - 2 * ambiguous, 8, 2 * ambiguous, AMBER);
            box(p, x + 8, y + 102 - 2 * remaining, 8, 2 * remaining, TEAL);
            write(p, x + 2, y + 115, label(n), 8, MONO);
            write(p, x + 1, y + 32, String(ambiguous).padStart(2), 8, "F5", AMBER);
        });
        box(p, 81, y + 102, 463, 0.6, MUTED);
        write(p, 70, y + 135, "Different outputs (counts above bars)", 9, "F4", AMBER);
        write(p, 320, y + 135, "Different successor states", 9, "F4", TEAL);
    } else if (name === "routing") {
        const rows = evidence.campaign.rows.filter(row => row[0] === 24);
        rows.forEach((row, i) => {
            const line = y + 50 + 18 * i;
            write(p, 70, line, row[1], 9, MONO);
            row[5].split("").forEach((who, k) => {
                const x = 153 + k * 12;
                box(p, x, line - 10, 11, 13, who === "A" ? NAVY : TEAL);
                write(p, x + 3, line, who, 8, MONO, WHITE);
            });
        });
        box(p, 440, y + 35, 1, 77, AMBER);
        write(p, 398, y + 31, "24 | 25", 9, MONO, AMBER);
        write(p, 71, y + 130, "A   original", 9, "F5");
        write(p, 153, y + 130, "B   replacement", 9, "F5", TEAL);
        write(p, 325, y + 130, "32 observations per row", 9, MONO, MUTED);
    } else {
        ["Input", "Original", "Compare", "Publish"].forEach((s, i) => {
            const x = 73 + 124 * i;
            box(p, x, y + 33, 93, 21, i === 3 ? TEAL : NAVY);
            write(p, x + 12, y + 47, s, 10, "F4", WHITE);
            if (i !== 3) write(p, x + 98, y + 47, "->", 10, "F5", TEAL);
        });
        write(p, 73, y + 76, "Control   ------>   full reply checked at each position", 10, MONO);
        write(p, 73, y + 94, "Candidate  ----->   replay at cut, then compare each new reply", 10, MONO);
        write(p, 73, y + 111, "A rejected reply is dropped. The original stays current.", 9, "F1", TEAL);
    }
    book.top += h + 12;
}


function chapter(book, raw, index, evidence, identity) {
    const [title, ...lines] = raw.trimEnd().split("\n");
    const tag = "C" + label(index + 1);
    section(book, title, tag);
    const part = index < 15 ? "RESEARCH PROGRAM" : "STUDY 01";
    write(book.current, 59, 79, tag + "   /   " + part, 9, "F5", TEAL);
    write(book.current, 58, 108, title, 22, "F4", NAVY, 495);
    book.top = 126;
    let code = null;
    for (const rawLine of lines) {
        if (rawLine.startsWith(CODE)) {
            if (code) {
                block(book, code);
                code = null;
            } else code = [];
            continue;
        }
        if (code) {
            code.push(rawLine);
            continue;
        }
        if (!rawLine.trim()) continue;
        const fig = /^<!-- FIGURE (\w+) -->$/.exec(rawLine);
        if (fig) {
            figure(book, fig[1], evidence, identity);
            continue;
        }
        if (rawLine.startsWith("### ")) {
            room(book, 94);
            write(book.current, 61, book.top + 15, rawLine.slice(4), 12, "F4", TEAL);
            book.top += 23;
            continue;
        }
        const urls = [];
        const line = rawLine.replace(/\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g, (_, label, url) => {
            urls.push(url);
            return label;
        });
        const lead = /^\*\*(.+?)\*\* (.+)$/.exec(line);
        if (lead && /^\d+ \//.test(lead[1])) {
            const note = lead[2];
            room(book, 23 + wrap(note, 12.25, "F2", 476).length * 15.8 + 10);
            write(book.current, 61, book.top + 13, lead[1], 10.5, "F4", TEAL, 488);
            book.top += 18;
            prose(book, note);
            continue;
        }
        if (urls.length) {
            const length = wrap(line, 11.65, "F2", 476).length * 14.9 + 10;
            room(book, length);
            const y = book.top;
            prose(book, line, "reference");
            urls.forEach((url, i) => {
                const w = 484 / urls.length;
                const x = 59 + i * w;
                book.current.links.push({x, y, w, h: length - 3, url});
                box(book.current, x, y + length - 6, w - 5, 0.5, LINE);
            });
        } else if (line.startsWith("> ")) prose(book, line.slice(2), "quote");
        else prose(book, line.replace(/\*\*/g, ""));
    }
    insist(code === null, "open code fence");
}

function appendix(book, entry) {
    const tag = "A" + entry.ordinal;
    section(book, entry.name, tag);
    write(book.current, 59, 79, tag + "   /   SOURCE ATLAS", 9, "F5", TEAL);
    write(book.current, 58, 106, entry.name, 17, "F5");
    write(book.current, 60, 126, "SHA-256  " + entry.sha, 9.4, MONO, MUTED);
    book.top = 144;
    for (const s of entry.sections) {
        const count = wrap(s.note, 9.5, "F1", 474).length;
        const heading = s.name === "_" ? "Module and inputs" : s.name;
        const n = Math.min(13, s.end - s.at);
        room(book, 32 + 12.6 * count + n * 10.6);
        box(book.current, 58, book.top, 496, 0.7, LINE);
        write(book.current, 60, book.top + 14, "L" + (s.at + 1), 9.2, "F5", AMBER, 40);
        write(book.current, 109, book.top + 14, heading, 10.1, "F5", TEAL, 440);
        book.top += 19;
        prose(book, s.note, "note");
        for (let i = s.at; i < s.end; i++) {
            const line = entry.lines[i];
            if (i === entry.lines.length - 19) room(book, 19 * 10.6);
            if (line === "" && book.top + 21.2 > 732) continue;
            room(book, 10.6);
            const p = book.current;
            write(p, 50, book.top + 8.2, String(i + 1).padStart(4), 7.3, MONO, MUTED, 22);
            box(p, 72, book.top, 0.7, 10.6, LINE);
            const accent = /^ *(#|\/\/)/.test(line);
            write(p, 78, book.top + 8.2, line, 8.2, MONO, accent ? TEAL : NAVY, 483);
            book.top += 10.6;
        }
        book.top += 8;
    }
}

function stream(data, fields = "") {
    return "<< /Length " + data.length + " " + fields + ">>\nstream\n" + data + "\nendstream";
}

function attachment(name, source, digest) {
    const hex = [];
    for (let i = 0; i < source.length; i += 48) {
        let line = "";
        for (const c of source.slice(i, i + 48)) line += c.charCodeAt(0).toString(16).padStart(2, "0");
        hex.push(line);
    }
    const mark = "%TRINITY01 " + name + " " + source.length + " " + digest(source);
    return mark + "\n" + stream(hex.join("\n") + ">", "/Type /EmbeddedFile /Filter /ASCIIHexDecode ");
}

function serialize(book, files, digest, title) {
    const objects = [null];
    const add = data => objects.push(data) - 1;
    const ref = number => number + " 0 R";
    const root = add(null);
    const pages = add(null);
    const outlines = add(null);
    const fonts = ["Helvetica", "Times-Roman", "Courier", "Helvetica-Bold", "Courier-Bold"];
    const resources = fonts.map((face, i) => {
        const obj = add("<< /Type /Font /Subtype /Type1 /BaseFont /" + face + " >>");
        return "/F" + (i + 1) + " " + ref(obj);
    }).join(" ");
    const ids = book.pages.map(() => add(null));
    const target = n => "[" + ref(ids[n - 1]) + " /Fit]";
    book.pages.forEach((p, i) => {
        const content = add(stream(p.commands.join("\n")));
        const links = p.links.map(a => {
            const points = [a.x, 792 - a.y - a.h, a.x + a.w, 792 - a.y];
            const action = a.url ? "/A << /S /URI /URI (" + escapePDF(a.url) + ") >>" :
                                   "/Dest " + target(a.dest);
            const rect = points.map(x => x.toFixed(2)).join(" ");
            return ref(add("<< /Type /Annot /Subtype /Link /Rect [" + rect +
                           "] /Border [0 0 0] " + action + " >>"));
        });
        objects[ids[i]] = "<< /Type /Page /Parent " + ref(pages) +
            " /MediaBox [0 0 612 792] /Resources << /Font << " + resources + " >> >>" +
            " /Contents " + ref(content) + " /Annots [" + links.join(" ") + "] >>";
    });
    objects[pages] = "<< /Type /Pages /Count " + ids.length + " /Kids [" + ids.map(ref).join(" ") + "] >>";
    const marks = book.index.map(() => add(null));
    book.index.forEach((e, i) => {
        const prev = i ? " /Prev " + ref(marks[i - 1]) : "";
        const next = i + 1 < marks.length ? " /Next " + ref(marks[i + 1]) : "";
        objects[marks[i]] = "<< /Title (" + escapePDF(e.tag + "   " + e.title) + ") /Parent " +
                            ref(outlines) + prev + next + " /Dest " + target(e.number) + " >>";
    });
    objects[outlines] = "<< /Type /Outlines /First " + ref(marks[0]) +
                        " /Last " + ref(marks[marks.length - 1]) + " /Count " + marks.length + " >>";
    const names = ASSETS.map(name => [name.replace(/\//g, "__"), name]).sort();
    const entries = names.map(([flat, name]) => {
        const file = add(attachment(name, files[name], digest));
        const spec = add("<< /Type /Filespec /F (" + flat + ") /Desc (" + name +
                         ") /EF << /F " + ref(file) + " >> >>");
        return "(" + flat + ") " + ref(spec);
    });
    const info = add("<< /Title (" + escapePDF(title) + ") /Author (Free Computation)" +
                     " /Subject (The Living System / Volume I / Study 01) >>");
    objects[root] = "<< /Type /Catalog /Pages " + ref(pages) + " /Outlines " + ref(outlines) +
                    " /Names << /EmbeddedFiles << /Names [" + entries.join(" ") + "] >> >> >>";
    let pdf = "%PDF-1.7\n";
    const offsets = ["0000000000 65535 f "];
    for (let i = 1; i < objects.length; i++) {
        insist(objects[i], "unresolved object " + i);
        offsets.push(String(pdf.length).padStart(10, "0") + " 00000 n ");
        pdf += i + " 0 obj\n" + objects[i] + "\nendobj\n";
    }
    const start = pdf.length;
    pdf += "xref\n0 " + objects.length + "\n" + offsets.join("\n") + "\n";
    pdf += "trailer\n<< /Size " + objects.length + " /Root " + ref(root) + " /Info " + ref(info) +
           " >>\nstartxref\n" + start + "\n%%EOF\n";
    insist(pdf.length <= 4000000 && !/[^\x20-\x7e\n]/.test(pdf), "PDF kit bounds");
    return pdf;
}

function build(files, digest) {
    for (const name of ASSETS) {
        const data = files[name];
        insist(data && data.endsWith("\n") && !/[^\x20-\x7e\n]/.test(data), "source encoding " + name);
    }
    const listings = catalog(files, JSON.parse(files["research/notes.json"]), digest);
    const manuscript = files["research/manuscript.md"];
    const evidence = JSON.parse(files["research/evidence.json"]);
    const identity = JSON.parse(files["research/identity.json"]);
    const title = manuscript.split("\n")[0].slice(2);
    const book = {index: [], pages: [cover(title), page("CONTENTS I"), page("CONTENTS II")], figures: 0};
    const chapters = manuscript.split(/^## /m).slice(1);
    chapters.forEach((s, i) => chapter(book, s, i, evidence, identity));
    for (const item of listings) appendix(book, item);
    contents(book);
    book.pages.forEach((p, i) => {
        insist(p.rows > 0, "empty page " + (i + 1));
        if (i > 0) ink(p, i + 1, book.pages.length);
    });
    const stats = {pages: book.pages.length, chapters: chapters.length, figures: book.figures,
                   listings: listings.length, attachments: ASSETS.length,
                   structures: listings.reduce((n, e) => n + e.sections.length - 1, 0)};
    return {pdf: serialize(book, files, digest, title), md: markdown(files, listings), stats};
}

if (typeof module !== "undefined" && require.main === module) {
    const fs = require("fs");
    const path = require("path");
    const crypto = require("crypto");
    const root = path.dirname(__dirname);
    const files = {};
    for (const name of ASSETS) files[name] = fs.readFileSync(path.join(root, name), "utf8");
    const result = build(files, s => crypto.createHash("sha256").update(s).digest("hex"));
    for (const type of ["pdf", "md"]) {
        const target = path.join(__dirname, "the-living-system." + type);
        if (process.argv.length === 3 && process.argv[2] === "--check") {
            insist(fs.readFileSync(target, "utf8") === result[type], "stale " + target);
        } else {
            insist(process.argv.length === 2, "expected no arguments or --check");
            fs.writeFileSync(target, result[type], "utf8");
        }
    }
    console.log(JSON.stringify(result.stats));
}
```

## Appendix 14 / research/identity.py

A separate falsification test asks what an observer can infer about a computation. The seven replacements are labels in a schedule. COUNT fixes the trace length. BUDGET is a bound in invented ticks. No machine or clock is sampled.

SHA-256  2408e67797e0cd079898b1ddb24d2f1263fb294e6a6050baaa5dc1e87f0475fa

**L15 / Work**

The mutable object represents one workload instance. Both integers must evolve consistently. A fresh object can recover both from the input prefix, which makes it a useful counterexample to an identity test based only on values.

**L18 / Work.__init__**

Both accumulators start at zero on every construction. Resetting them repeatedly creates real new instances inside the model while leaving no visible generation field in the reply.

**L22 / Work.accept**

Add the next odd number to obtain a square, then accumulate that square. The observer gets a copy of the two values and cannot see which object performed the additions.

**L28 / expected**

Use the square and the closed form for the sum of the first n squares. This oracle never reuses the workload's accumulator, so a mistaken recurrence need not agree with its checker.

**L33 / generate**

At each multiple of four, record the scheduled change. In the restart arm create another workload and replay its input prefix silently. Assign both arms the same stipulated timestamps to isolate what the reply stream can reveal.

**L53 / external**

Check coverage, exact integer format, sequence, both arithmetic answers and positive bounded gaps including the initial response. Restrict this function to the visible rows so it cannot learn a hidden restart from the simulator.

**L72 / assess**

Combine the visible record with separate model facts about machine, generation and ordered retirements. A recorded violation outweighs an absent fact. Missing evidence alone cannot establish continuity. The function presumes simulator records and authenticates nothing.

**L95 / experiment**

Construct the two arms, check their visible records coincide, then disturb one aspect at a time. Keep both histories and the shared output so readers can independently compare the observations underlying the classifications.

**L102 / experiment.check**

Require the prespecified classification and reason in each case. Save the external verdict alongside the combined one. A reader can see exactly when the extra evidence changes the conclusion.

```python
"""An observational counterexample for the Ship of Theseus protocol.

One synthetic tick is a unit of the model. No timings or host identities
in this file describe a physical machine.
"""

import json


STAGES = ('libraries', 'services', 'drivers', 'linux', 'mach-hurd', 'king', 'remainder')
COUNT = 32
BUDGET = 3


class Work:
    """Two live integers updated by addition alone."""

    def __init__(self):
        self.square = 0
        self.total = 0

    def accept(self, n):
        self.square += 2 * n - 1
        self.total += self.square
        return [self.square, self.total]


def expected(n):
    # Independent closed forms for the responses to challenges 1 through n.
    return [n * n, n * (n + 1) * (2 * n + 1) // 6]


def generate(restart=False):
    work = Work()
    generation = 1
    visible = []
    history = []
    retired = []
    for n in range(1, COUNT + 1):
        if n > 1 and (n - 1) % 4 == 0:
            stage = STAGES[(n - 1) // 4 - 1]
            retired.append([n - 1, stage])
            if restart:
                work = Work()
                generation += 1
                for earlier in range(1, n):
                    work.accept(earlier)
        visible.append([n, 2 * n] + work.accept(n))
        history.append([n, 'machine-A', generation])
    return visible, history, retired


def external(rows):
    # A complete observer log is part of this model's assumptions.
    if len(rows) != COUNT:
        return 'coverage'
    previous = 0
    for n, row in enumerate(rows, 1):
        if (not isinstance(row, list) or len(row) != 4 or
                any(type(x) is not int for x in row)):
            return 'format'
        if row[0] != n:
            return 'sequence'
        if row[2:] != expected(n):
            return 'value'
        if not 0 < row[1] - previous <= BUDGET:
            return 'gap'
        previous = row[1]
    return 'matches'


def assess(rows, history, retired):
    reason = external(rows)
    if reason != 'matches':
        return 'contradicted', reason
    # The simulator supplies privileged facts that the external log lacks.
    # A real experiment would have to establish their provenance separately.
    incomplete = history is None or retired is None
    for n, record in enumerate(history or [], 1):
        if record is None:
            incomplete = True
            continue
        if record != [n, 'machine-A', 1]:
            return 'contradicted', 'lineage'
    if len(history or []) != COUNT:
        incomplete = True
    plan = [[4 * n, name] for n, name in enumerate(STAGES, 1)]
    if retired is not None and retired != plan[:len(retired)]:
        return 'contradicted', 'inventory'
    if incomplete or len(retired or []) != len(plan):
        return 'inconclusive', 'incomplete'
    return 'consistent', 'model-only'


def experiment():
    visible, history, retired = generate()
    replay, changed, again = generate(True)
    if visible != replay or retired != again or changed == history:
        raise ValueError('control did not reproduce the external stream')
    cases = []

    def check(label, rows, origin, receipt, status, reason):
        result = assess(rows, origin, receipt)
        if result != (status, reason):
            raise ValueError('unexpected classification for ' + label)
        cases.append([label, external(rows)] + list(result))

    check('continuous', visible, history, retired, 'consistent', 'model-only')
    check('restarted', replay, changed, again, 'contradicted', 'lineage')
    check('outputs-only', visible, None, None, 'inconclusive', 'incomplete')
    check('unretired', visible, history, retired[:-1], 'inconclusive', 'incomplete')
    check('reordered', visible, history, retired[::-1], 'contradicted', 'inventory')
    partial = history[:]
    partial[12] = None
    check('no-witness', visible, partial, retired, 'inconclusive', 'incomplete')
    migrated = history[:]
    migrated[12] = [13, 'machine-B', 1]
    check('remote', visible, migrated, retired, 'contradicted', 'lineage')
    check('dropped', visible[:-1], history, retired, 'contradicted', 'coverage')
    for name, field, delta, reason in (('duplicate', 0, -1, 'sequence'),
                                       ('wrong-sum', 3, 1, 'value'),
                                       ('slow', 1, 2, 'gap'),
                                       ('reversed-clock', 1, -3, 'gap')):
        altered = [row[:] for row in visible]
        affected = altered[12:] if field == 1 else altered[12:13]
        for row in affected:
            row[field] += delta
        check(name, altered, history, retired, 'contradicted', reason)
    return {'study': 'identity-01', 'units': 'synthetic ticks',
            'max_gap': BUDGET, 'identical_outputs': True,
            'columns': ['case', 'external', 'joint', 'reason'], 'cases': cases,
            'shared_trace': visible, 'continuous_history': history,
            'replay_history': changed, 'retirement_plan': retired}


if __name__ == '__main__':
    print(json.dumps(experiment(), sort_keys=True, separators=(',', ':')))
```

## Appendix 15 / research/audit.js

This second implementation uses unsigned words with the actual length supplied separately to preserve leading zeros. Its largest word is 27 bits. JavaScript bit operations suffice at this width. The command block reads the frozen research data and prints the observations it independently checked.

SHA-256  c518ab4c65f42af94215699654eaa142e3f4caf15759418e358525cb3560550c

**L5 / result**

Locate the most recent low reading and decision change by index. Count adjacent bit differences to determine whether a recovery needs two or three readings. Encode the decision, event and delay in separate decimal fields so equal codes are equivalent on this alphabet.

**L38 / pairs**

Enumerate each suffix twice, once after a leading zero and once after a leading one. Compute the whole history anew for each arm. The explicit work is manageable here and avoids reusing the Python state sets or multiplicities.

**L53 / audit**

Compare every witness observation and every eight-bit prefix challenge with the frozen data. Check the exact separating endings against a formula, then require that both one-bit prefixes agree for every twenty-bit suffix. This checks a family of finite histories without assuming that a one-bit prefix covers every prior state.

**L58 / check**

Compare the complete ordered row using JSON arrays. A different event, confirmation count or delay terminates the audit before aggregate totals can conceal it.

```javascript
"use strict";

// Independent binary evaluator. Bits are consumed most significant first.
// Healthy fixed signals, no expiry, no sleep, one boot. No Trinity imports.
function result(word, length) {
    let lastLow = -1;
    let lastChange = 0;
    let previous = -1;
    let event = 0;
    for (let i = 0; i < length; i++) {
        const prefix = word >>> (length - i - 1);
        const good = prefix & 1;
        if (!good) lastLow = i;
        let waiting = 0;
        if (good && lastLow >= 0 && i - lastLow < 3) {
            const adjacent = prefix ^ (prefix >>> 1);
            let changes = 0;
            for (let k = 0; k < Math.min(i, 7); k++) changes += (adjacent >>> k) & 1;
            const required = changes >= 3 ? 3 : 2;
            waiting = Math.max(0, required - (i - lastLow));
        }
        // 0 means low, 1 ready, 2 and 3 have one or two confirmations left.
        const state = good ? 1 + waiting : 0;
        event = 0;
        if (state !== previous) {
            lastChange = i;
            if (previous < 0) event = 1;
            else if (previous === 1) event = 2;
            else event = state === 1 ? 3 : 4;
        }
        previous = state;
    }
    const quiet = length - 1 - lastChange;
    const delay = previous > 1 ? 5 : quiet >= 12 ? 120 : quiet >= 4 ? 60 : 30;
    return previous * 10000 + event * 1000 + delay;
}

function pairs(width) {
    // A one-bit prefix is sufficient to exhibit a difference when one is found.
    // A negative result here covers only these two possible prefix histories.
    const differences = [];
    const limit = 2 ** width;
    for (let suffix = 0; suffix < limit; suffix++) {
        const left = result(suffix, width + 1);
        const right = result(limit + suffix, width + 1);
        if (left !== right) {
            differences.push([suffix.toString(2).padStart(width, "0"), left, right]);
        }
    }
    return differences;
}

function audit(data) {
    const suffix = data.witness.common_suffix;
    if (suffix !== "11110" + "1".repeat(14)) throw new Error("unexpected challenge");
    const words = [0, 1].map(n => parseInt(String(n) + suffix, 2));
    const events = [null, "observed", "defer", "resume", "update"];
    const check = (x, y) => {
        if (JSON.stringify(x) !== JSON.stringify(y)) throw new Error("unexpected row " + x);
    };
    check(data.witness.rows.length, 20);
    data.witness.rows.forEach((row, i) => {
        const prefix = words.map(word => word >>> (19 - i));
        const answers = prefix.map(word => result(word, i + 1));
        const memory = prefix.map(word => word & 1 ? "available" : "low");
        const waiting = answers.map(n => Math.max(0, Math.floor(n / 10000) - 1));
        const change = answers.map(n => events[Math.floor(n / 1000) % 10]);
        check(row, [i + 1, ...memory, ...waiting, ...change, ...answers.map(n => n % 1000)]);
    });
    check(data.census.rows.length, 256);
    data.census.rows.forEach((row, i) => {
        const prefix = i.toString(2).padStart(8, "0");
        const full = result(parseInt(prefix + suffix, 2), 27);
        const narrow = result(words[0], 19);
        const wide = result(words[i & 1], 20);
        check(row, [prefix, full % 1000, narrow % 1000, wide % 1000,
                    Number(narrow !== full), Number(wide !== full)]);
    });
    const found = pairs(19);
    const predicted = [];
    for (let k = 1; k <= 4; k++) {
        predicted.push(["1".repeat(k) + "0".repeat(5 - k) + "1".repeat(14), 10060, 10120]);
    }
    check(found, predicted);
    check(pairs(20), []);
    check(data.certificate.rows.slice(-2), [[19, 2 ** 19, 4, 4], [20, 2 ** 20, 0, 0]]);
    return {witness: 20, census: 256, pairs: 2 ** 19 + 2 ** 20, differences: found};
}

if (typeof module !== "undefined" && require.main === module) {
    const fs = require("fs");
    const path = require("path");
    const record = fs.readFileSync(path.join(__dirname, "evidence.json"), "utf8");
    console.log(JSON.stringify(audit(JSON.parse(record))));
}
```
