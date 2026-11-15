# Shizuku community harvest — 2026-11-14
Scope: sources retrieved to S25; this is a curated snapshot, not every Shizuku repository or historical discussion.
Source clones: ~/ModSquad/06-modules/shizuku-source/
- awesome-shizuku: https://github.com/timschneeb/awesome-shizuku (README.md, 751 lines)
- shizuku-fdroid-repo: https://github.com/K3NOXOFFICIAL/shizuku-fdroid-repo (CATALOG.md, 584 lines; catalog claims 495 apps as of Nov 2)
- adv-install: https://github.com/austinsager/adv-install (installed Termux script, bash syntax checked)
- shizuku-termux: https://github.com/Order52/shizuku-termux (installed CLI v1.3.0, bash syntax checked)
- InstallWithOptions: https://github.com/zacharee/InstallWithOptions (source cloned, Android APK not installed)
- Service Keeper: https://github.com/sklndev/Service-Keeper (S25 APK installed, Shizuku authorization not verified)
Relevant forks: Shizuku Next, shevery, Porter, Shizako, ShizukuPlus, Stellar, Xhizuku, thedjchi's Shizuku; compare startup reliability and API compatibility before changing installed managers.
Community catalog buckets: Shizuku implementations, AI agents, Android Auto, Android TV, audio, automation, communication, customization, development utilities, device owner, display, file management, input, installers, networking, power, privacy, quick settings, software management, task managers, terminals, vendor-specific, development libraries.
Security review: shizuku-termux/install.sh modifies Termux shell startup files and enables allow-external-apps=true. Full installer deliberately NOT executed; only its CLI copied. This avoids changing existing boot and external command permissions without a separate review.
BLOCKED: rish reported Waiting for Shizuku authorization. No shell uid=2000 proof. adv-install runtime installation not tested. S26 remote connection absent.
Retrieval: cd ~/ModSquad/06-modules/shizuku-source; git -C awesome-shizuku log -1; cat shizuku-fdroid-repo/CATALOG.md
Next: audit source changes and release APK signatures; authorize Shizuku on S25; run uid check; install UI APK through approved Android installer; test with harmless package; reproduce on S26.
