# kt beginner's guide (version 1.2.0)

This guide is for someone who has never used software that searches for prime numbers. It takes you from
installing `kt` to your first find, and it explains every setting of the window in plain words. It does not
replace the [user guide](USER_GUIDE.md), which is the full reference. Where this guide says "see the user guide,
section ...", that section has the detail.

Contents: [What kt does](#what-kt-does) · [What you need, and installing](#what-you-need-and-installing) ·
[Opening the window and a first hunt](#opening-the-window-and-a-first-hunt) ·
[Every setting of the window](#every-setting-of-the-window) · [What you see while a hunt runs](#what-you-see-while-a-hunt-runs) ·
[When it finds a prime](#when-it-finds-a-prime) · [Stopping and continuing later](#stopping-and-continuing-later) ·
[Common questions](#common-questions) · [Glossary](#glossary)

## What kt does

`kt` looks for large prime numbers of chosen forms on your own PC. It sieves a range of numbers to throw out
the hopeless ones, tests the rest, proves each number that passes before it counts as a find, and writes a certificate for each proof (on a few lines of the spiral grids no proof can be made; such a number is reported "not proved" and is not a find). A
separate small Python program can check any certificate again without using any of `kt`'s code. It runs on the
processor, or on a graphics card when the card's driver allows it.

The words you will meet:

- **Prime.** A whole number above 1 that only 1 and itself divide exactly. 7 is prime; 9 is not, because 3
  divides it.
- **Twin primes.** Two primes that differ by 2, such as 11 and 13. Twin primes are the default kind in `kt`.
- **Digits.** The number of figures a number has when written out in ordinary decimal form. 1,000 digits is a
  number with a thousand figures. In `kt`, "size" always means digits.
- **Sieve.** A quick first pass that removes every candidate that has a small factor, so it cannot be prime.
  The sieve is cheap and saves most of the work.
- **Test.** A fast calculation that says whether a candidate is very probably prime. Most candidates fail it.
  A test is not yet a proof.
- **Proof.** A longer calculation that shows for certain that a number is prime. `kt` proves every number
  that passes its tests before it shows it to you as a find.
- **Certificate.** A short text file that holds what is needed to repeat the proof. Anyone can check it again.

`kt` does not promise a find. Large primes of these forms are rare, and at large sizes a search on one PC is
expected to take years (see the user guide, section "What kt does, and what it does not").

`kt` makes no network connections. The window is a page served on your own PC only, and it loads nothing from
the internet. What you find stays on your PC until you decide otherwise.

There are 20 kinds of prime in four families:

- multiples of a power of two, plus or minus 1 (K·2^m − 1 and K·2^m + 1): twin primes, single primes, pairs,
  triples, chains and bi-twins (nine kinds);
- powers of a base b (four kinds, one of them twins);
- sums of a few powers of 2 or 3 (three kinds of single primes);
- spirals on the square and triangular grids (four kinds of single primes).

The user guide's section "Kinds of prime" describes each one.

## What you need, and installing

You need a 64-bit (x86-64) PC running Windows or Linux. A graphics card helps, but you do not need one. `kt` uses
a graphics card when the card's driver provides OpenCL (a standard way for programs to compute on a graphics
card). On a PC with no card, or no OpenCL, `kt` runs on the processor, and that is fine. The fastest arithmetic
on the processor needs AVX-512, or AVX2 with FMA (sets of instructions that most processors of recent years
have); without them `kt` still runs, more slowly.

**Windows.** Download the installer from the project's Releases page and run it. It does not need administrator
rights. It installs for your user only and makes a folder `kt-results` in your Documents folder. It adds
Start-menu entries: **kt** opens the window, **kt command line** opens a command window, **kt user guide** opens the reference guide, **kt beginner's guide** opens this guide, and **Uninstall kt** removes the program. Windows may warn that the installer comes from an
unknown publisher, because the files are not signed. The Releases page has a file with the SHA-256 of every
download, so you can check a file first. From 1.1.0 the program has an icon: the letters kt on dark blue.

**Linux.** Download the `.tar.gz` file, unpack it and put the file `kt` into a folder that is on your PATH (the
user guide shows the commands). The window on Linux opens in your default web browser through `xdg-open`, so a
browser and `xdg-open` must be installed.

The certificate checker `recheck_cert.py` needs Python 3. It is optional. With the package gmpy2 it is fast;
without it, it still works but takes longer.

See the user guide, section "Install", for every step.

## Opening the window and a first hunt

**Open the window.** On Windows, choose **kt** in the Start menu. On Linux, type `kt gui` in a terminal. `kt`
starts a small server that serves one page on this computer only, and opens that page: on Windows as a window of its own (in Microsoft Edge when Edge is found), on Linux in your default web browser.
On Windows a console window shows beside it (the installer starts it minimised). That console belongs to the
page's server: closing it ends the server, not your hunts.

**The welcome panel.** The first time, the window asks two questions: which kind of prime to look for first, and
where to keep the results. Press **Begin** to take your answers, or **Skip** to keep twin primes and the usual
folder. You can change the folder later in Settings, and pick another kind on New hunt at any time.

**A first hunt, step by step.** These choices are small and safe. The user guide's command-line example finds two
single primes of 1,000 digits in a few seconds, as the user guide's section "First run on the command line" shows. In the window the device is checked and timed first, so allow some extra time at the start.

1. Open **New hunt**.
2. Under Step 1, press **Single** (one prime at a time).
3. Under Step 2, pick **Riesel prime** (the form K·2^m − 1). On the command line this kind is named `riesel`.
4. Under Size, press **1,000**.
5. Leave **Device** on **Automatic (recommended)**.
6. Under How long to run, tick **Stop after finds** and set the number to **2**. The hunt then ends by itself.
7. Leave the results folder as it is.
8. Press **Start hunt**. The window moves to **Running**.
9. When it ends, open **Hunts and finds**, then **Finds**, and open a find to see its certificate.

If you would rather look for twin primes, pick **Double** and the twin form, size **1,000**. The user guide's
measured time for twins of 1,000 digits is about 3 seconds per pair on the processor of one test PC (12
threads, runs of three pairs each); finds come by chance, so yours may take longer or be quicker.

## Every setting of the window

The window has six screens, chosen along the top or with Alt+1 to Alt+6: **New hunt**, **Running**,
**Hunts and finds**, **Tools**, **Settings** and **Help**. There is also a page for a single find, and a welcome
panel on the first run. This part goes through them in the order the window shows them.

### Welcome (first run only)

| Setting | What it means | If unsure |
|---|---|---|
| Kind of prime | The first kind to look for. You can pick another on New hunt at any time. | Leave twin primes. |
| Results folder | Where each hunt keeps its record, its certificates and its log. Give the whole path of a folder; `kt` makes it when needed. | Leave the one shown. |
| Begin | Takes your answers. | Press it. |
| Skip | Keeps twin primes and the usual folder. | Press it if you are in a hurry. |

### New hunt

At the top the page asks "What do you want to look for?". The form is in steps.

**Step 1: How many primes together?** Four buttons: **Single** (one prime), **Double** (two primes),
**Triple** (three primes) and **Quadruple** (four primes). Your choice decides which forms Step 2 lists. Twin
primes are a Double. If unsure, press **Single**: single primes are found fastest.

**Step 2: Which form?** A list of forms, grouped under the heading of their family. Each form shows its
equation, a line saying what it is, how it is proved ("Proved by ..."), and a tag that says "Runs on the
processor and the graphics card" or "Runs on the processor only". The note under the list says what the
letters mean (K, m, b, n, k, p, a, L, z and so on); these are whole numbers that the program chooses for you.
If unsure, take the first form of the family.

**Size.** "Size of the largest number, in decimal digits." Seven buttons: **1,000**, **5,000**, **10,000**,
**50,000**, **100,000**, **200,000** and **Other...**. **Other...** shows a **Digits** box where you type any
number from 2 up. Small sizes give finds quickly; large ones take much longer. The line under the buttons gives
the graphics card's range for this form (from 1.2.0 the card takes the forms K·2^m ± 1 from 2,000 digits)
and says "Processor: any size; above about 20,000 digits the processor is slow." If a range of b, k, p or a is given under More settings, that range sets the size and the digits are
not used; the window says so. If unsure, press **1,000** for a first try; the user guide suggests 1,000 digits
for single primes, and 5,000 or 10,000 for twins.

**Device.** Where the tests run. The choices are:

- **Automatic (recommended).** The program measures the processor and the graphics card for this hunt and takes
  the faster, preferring the graphics card when they are close. A resumed hunt keeps its device, and a hunt of a
  few seconds stays on the processor.
- **Processor**, with the number of threads it has.
- **Graphics card:** one entry for each card found, with its name and memory. A card that cannot run this hunt is
  listed as "Not for this hunt" with the reason.

With no card, the window says "No graphics card found. kt will use the processor. That is fine." If unsure,
leave **Automatic**.

**Check this device.** Runs a short self-test that checks the device calculates correctly; the page says it takes
about a minute. The processor has no separate self-test: every test of a hunt carries its own error check. The
result says "Passed: this device calculates correctly." or "Failed". If unsure, run it once if you have a card.

**How long to run.**

| Setting | What it means | If unsure |
|---|---|---|
| Stop after a time (tick box, amount, unit: minutes, hours or days) | Ends the hunt after this long. The hunt finishes its current batch first, so it can end a little late. | Tick it for a first try, for example 10 minutes. |
| Stop after finds (tick box, number) | Ends the hunt once it has this many proved finds. | Tick it with 1 or 2 for a first try. |

With neither ticked, the line under them says "Runs until you stop it." With both ticked, the hunt stops at
whichever comes first.

**Where results go.**

| Setting | What it means | If unsure |
|---|---|---|
| Results folder | The folder for this hunt's record, certificates and log. | Leave the one shown. |
| Open folder | Opens that folder. | Use it to look at your certificates. |
| Name of this hunt | The hunt's tag, used for its file names. To continue the hunt later, pick it in Hunts and finds. | Leave the suggested name. |

A hunt's name may use letters, digits, `-`, `_` and `.` only. The hunt's files are listed in the user
guide, section "Where files are written".

**Use of this PC.**

| Setting | What it means | If unsure |
|---|---|---|
| Processor threads | How many threads of the processor the hunt may use. The list starts with All and goes down. Fewer threads leave more of the PC free and make the hunt slower. Setting a number turns off the speed trial at the start. | Leave **All**. |
| Run at low priority, so the PC stays quick for other work | Other programs get the processor first; when nothing else needs it, the hunt runs at full speed. The window starts the hunt at "below normal" priority on Windows, nice 10 on Linux. It is ticked unless you change it in Settings. | Leave it ticked. |

**More settings.** Press **More settings** to open the fold. The page says: leave these as they are unless you
have a reason. The command shown beside the form changes as you change them. Which fields appear depends on the
form you chose.

| Setting | What it means | If unsure |
|---|---|---|
| Starting point | The seed: a number that picks where in the range the search starts and in which order it tests. Each new hunt gets a random one, so two people rarely search the same numbers. Any number works. On the command line the seed is 0 unless you give one. | Leave the random one. |
| Level n | Powers of a base. The numbers are built on b^(2^n): b multiplied by itself 2^n times. Empty means kt takes the smallest n at which the size can be reached, so the bases b are as large as allowed. To use the graphics card with these forms, give n (11 to 23) and a range of b. | Leave it empty. |
| Range of b | Powers of a base. Search only the bases b from the first number up to the second (not included), below 2,147,483,648. The range then sets the size, so the digits are not used. Needs the level n. | Leave it empty. |
| Level m | The "roof" form, 2^(2m) − k·2^m + 1: the m. Empty means the smallest m at which k = 3 reaches the size. | Leave it empty. |
| Range of k | The "roof" form. Search only the k (multiples of 3, below 2^m) from the first number up to the second (not included). The range sets the size. Needs the level m. | Leave it empty. |
| Range of p | The Gaussian and Eisenstein Mersenne norms. Search only the primes p from the first number up to the second (not included), below 2,147,483,648. The range sets the size. | Leave it empty. |
| Power L | The spiral forms. The L of z^L: z multiplied by itself L times. A power of 2 (1, 2, 4, 8, ...); for the triangular grid also 3 times a power of 2. Empty means the largest allowed L up to the digits divided by 8. | Leave it empty. |
| Row b | The spiral forms. The b of z = a + b·i (or a + b·ω): the hunt walks along one row of the grid, b fixed and a growing. Empty means the smallest b whose row starts at the size. | Leave it empty. |
| Multiplier power j | The spiral form with a multiplier. The j of the multiplier (1 + i)^j, from 1 to 64. Empty means 1. | Leave it empty. |
| Range of a | The spiral forms. Search only the a from the first number up to the second (not included), below 2,147,483,648. The range sets the size. Needs L and b. | Leave it empty. |
| Bits of K | The forms K·2^m ± 1. How large K may be: between 2 and 62 bits, 40 by default. More bits give a wider range at the same size. | Leave **40**. |
| Exactly this many digits | The forms K·2^m ± 1. Every number found has exactly the size asked for. Without it, some may have one digit fewer. Ticked by default. | Leave it ticked. |

Each of these fields also shows the matching command-line option in small type, for example `--seed` or `--n`.

**New in 1.1.0: Keep the single primes this hunt meets.** The last tick box under More settings, shown for the
forms with more than one number (twins, pairs, triples, chains, bi-twins and the cyclotomic twins). A twin hunt tests K·2^m − 1 first and K·2^m + 1
only when the first is prime. So the hunt often meets a number that is prime by itself while its partner is not.
With the box ticked, each such prime is written to a list in the results folder: the file with the hunt's name
and `.singles.txt`, one line for each prime: the number written out, its digits, its form and the test that showed it prime. That
test is the same one the hunt uses for its finds; what these primes do not get is a certificate. Any of them can
be given one afterwards with **Prove a number** under Tools, or with `kt prove`. There, pick the single-prime kind of the number's form, not the hunt's kind: Riesel prime for a number that ends in −1, Proth prime for one that ends in +1, Cyclotomic primes (+1) for one from a hunt for cyclotomic twins. Then type its values as the list writes them (for `3*2^955-1`, K = 3 and m = 955). The list is short: the hunt's
sieve only keeps candidates where every number could still be prime, so it meets far fewer single primes than a
hunt for single primes would find. Ticking the box costs no time. A hunt started with the box ticked goes on keeping its list when you continue it from the window; on the command line, give `--keep-singles` again. The box is off by default. If unsure, leave it off.

**Start hunt** begins the hunt. **Measure speed first** measures how fast this PC tests numbers of this kind and
size (about 30 seconds) so that "Before you start" can give a figure. If unsure, press **Start hunt**.

**Before you start** (the panel on the right). It shows the expected time per find on this PC. Finds come by
chance. From the size and the kind, the program knows how many numbers it must test, on average, for one find. It
measures how many numbers this PC tests per second. The first divided by the second is the average time per find.
Some finds come much sooner, some much later. The time to set up and to sieve is not included. A speed measured at
another size is scaled, and the panel says so; a speed from another PC is never used. Where no figure can be
worked out, the panel says "Not estimated" and why. The fold **How this is worked out** repeats this. If no speed
is measured yet, the panel offers **Measure now (about 30 seconds)**, and later **Measure again**. It may also
show the chance of a find in a given time and the device it chose and why.

**The same command in a terminal** (also on the right). The exact `kt hunt` command the window will run. Typed in
a terminal, it does the same thing (low priority aside). **Copy** copies it. With low priority ticked, the window
adds a note on how to do the same in a terminal.

### Running

This screen shows the hunt that is going. With no hunt running it says "No hunt is running." A small dot beside
**Running** in the top bar shows that one is. See [What you see while a hunt runs](#what-you-see-while-a-hunt-runs)
for the figures. The buttons:

| Button | What it does |
|---|---|
| Pause | Saves and stops. kt cannot hold a hunt half-way in memory, so a pause ends the hunt's program at the end of its current batch. |
| Resume | Starts the hunt again from where it was saved, with the same settings. A time limit counts again from Resume. |
| Stop | Finishes the current batch and saves. You can continue later from Hunts and finds. |
| Continue (or Continue with other settings) | Appears when a hunt has ended, unless its range is used up; it opens the Continue panel described under Hunts and finds below. |
| Details | A fold that shows the hunt's own lines and a log. |

Closing the window does not stop the hunt. Use **Stop**.

### Hunts and finds

Two lists, chosen with the buttons **Hunts** and **Finds**. The page's first line gives the results folder.

**Hunts.** A table of every hunt in the results folder: **Name**, **Kind and size**, **Finds**, **Tests done**,
**State**, and the buttons for that row:

| Button | What it does |
|---|---|
| Show | For a running hunt: opens it on Running. |
| Stop | Stops a running hunt at the end of its current batch. |
| Continue | Goes on with a stopped hunt. For a hunt that reached its target it reads "Continue with a new target". |
| New range | Appears when a hunt's range is used up: starts a hunt with the same settings in a new range. |
| Finds | Lists the finds of that hunt. |

A hunt locked by `kt` on another computer is not touched from here.

**Continue** opens a panel. Only the stop rules, the device, the threads and low priority can change when you continue; the rest
is fixed by the hunt's record. The panel has **Device**, **Processor threads**, **Run at low priority...**, **Stop
after a time** (amount and unit), **Stop after finds**, then **Continue** and **Cancel**. The number of finds
counts every find of this hunt, also those already made. If unsure, leave the panel as it opens.

**Finds.** Every find of every hunt in the folder, newest first. A **Kind** filter ("All kinds" or one kind).
Columns: **Find**, **Kind**, **Digits**, **Found**, **Hunt**, **Checked again**, and an **Open** button. Each find
shown was proved by `kt` before it was listed.

### A find (its own page)

Opened from the Finds list. It shows "Proved:" and the numbers, then:

| Part | What it is |
|---|---|
| Certificate | The certificate's name and path. **Show certificate** shows its text. **Open the results folder** opens the folder. **Copy the numbers** copies the numbers of the find. |
| Check again | **Check again** repeats every proof of this find from its certificate, twice: with kt's own checker, and with the separate checker `recheck_cert.py`. The separate checker needs Python 3; with the gmpy2 package it is faster. |
| Text for reporting this find | A ready text to copy, with **Copy text**. |
| Back | Returns to the list. |

The page says that nothing has been sent anywhere. Whether and where you announce a find is your choice.

### Tools

Small jobs that are not a hunt.

**Prove a number.** Tests every number of one find of a kind and, when all are prime, proves them and writes a
certificate to the folder `certs` in the results folder. Nothing else is written. It is the window's form of
`kt prove`. Fields: **Kind of prime**, then the fields that kind needs, then **Prove**:

| Field | Used for | What it is |
|---|---|---|
| K and m | The forms K·2^m ± 1 (and k and m for the roof form) | The multiplier and the power. For roof, k is a multiple of 3. |
| p | The Mersenne norm forms | A prime below 2,147,483,648 (from 5 for the Eisenstein norms). |
| a and b | The spiral forms | Whole numbers (they may be negative) of z = a + b·i, or a + b·ω on the triangular grid; below 2,147,483,648 in size. |
| L | The spiral forms | The power, a power of 2 (for the triangular grid also 3 times a power of 2). |
| j | The spiral form with a multiplier | The power of the multiplier (1 + i)^j, 1 to 64. |
| b and n | The powers of a base | b is the base, a whole number from 2 (even for the generalised Fermat primes); n is the level, from 1 (from 2 for the cyclotomic forms) up to 24. |

The result says whether the number is prime, proved, and where the certificate is. On a few lines of the spiral
grids the proof cannot be made and the number is reported "not proved"; that is not a find.

**Estimate.** Measures how fast this PC tests numbers of a kind and size (about 30 seconds) and works out the
expected time per find. The measurement is kept for New hunt. Fields: **Kind of prime**, **Size of the largest
number, in decimal digits** (10,000 to start with), **Device**, and the button **Measure and estimate**.

**Check the graphics card.** Runs the card's self-test: its arithmetic against a model and against exact
arithmetic, and a short run of whole checked tests with one deliberately changed number that must be caught.
About a minute. Fields: **Graphics card** (a list) and the button **Check the card**.

### Settings

Choices that apply to new hunts and to the window. Press **Save** to keep them.

| Setting | What it means | If unsure |
|---|---|---|
| Default results folder | The results folder New hunt starts with. On Windows it is `kt-results` in your Documents folder, on Linux `~/kt-results`, unless you change it. | Leave it. |
| Default device | The device New hunt starts with: Automatic, the processor, or a card. | Leave **Automatic**. |
| Processor threads | The default number of processor threads for new hunts. | Leave **All**. |
| Run hunts at low priority, so the PC stays quick for other work | The default of the low-priority tick box. Ticked unless you change it. | Leave it ticked. |
| Colours | **As the system is set (light or dark)**, **Light** or **Dark**. Text size follows the browser's zoom (Ctrl and + or −). | Leave the system setting. |
| End the window's server after this many minutes without a page open | When no window has been open for this time, the page's server ends by itself. 0 means never. Hunts are not affected: they keep running. The default is 10 minutes. | Leave **10**. |

### Help

A screen of notes inside the window: **First steps**, **How the window works**, **How the estimate is worked
out**, **Your finds**, **Keyboard** (Alt+1 to Alt+6 for the screens; Tab to move; Enter in the form starts the
hunt) and **About** (the version, the licence, and where to look for updates; the program makes no automatic
check).

### What the window does not have yet

Most options of a hunt are not in More settings: the number of K, the next window, the sieve depth, the
arithmetic, the order of the tests, spot checks, the speed trial, the batch, the vector width and the test cap.
Twins of the family k·n² ± 1 cannot be started from the window. For those, use the command line (see the user
guide, section "Commands and options").

## What you see while a hunt runs

On **Running**, a row of stages shows where the hunt is: **Checking the device**, **Measuring speed**,
**Sieving**, **Testing**, **Proving**. While it sieves, a bar shows how far the sieve has got.

Six tiles give the figures:

| Tile | What it means |
|---|---|
| Tests done | How many numbers the hunt has tested. |
| Tests per second | How fast the tests run. From 1.1.0 this is the rate of the tests only: the seconds spent proving finds (writing each certificate and checking it again) are not counted in it. |
| Expected time to the next find | The average time to the next find at this rate. Finds come by chance, so the real wait can be much shorter or much longer. |
| Finds so far | How many proved finds the hunt has made. |
| Running for | The time the hunt has run. |
| Planned end | When the hunt will stop, if you set a time limit. |

A line under the tiles counts the **checks**. Every fast test carries a check (the Gerbicz check) that catches
calculation errors. If a check finds an error, the page says so. The number is tested again with exact
arithmetic, so no result is affected. One error can be chance. More than one means the device is not
calculating reliably: it may be too hot, overclocked, or need a new driver. Stop the hunt and press **Check this
device** on New hunt; make sure the PC is not too hot and the graphics card is not overclocked, and install the
newest driver from the card's maker. Until the device passes again, you can continue the hunt on the processor.

**Details** shows the hunt's own lines. They are the same lines as on the command line. The ones you will meet
most:

| Line begins with | What it means |
|---|---|
| `results folder: ...` | The folder the record, the sieve file and the certificates go to. |
| `start-up took S s: ...` | New in 1.1.0. How long the hunt took before its first sieve stage, and which step took how long (the processor's timing, the graphics card's check, its trial). A step under a twentieth of a second is not named. The first hunt of a size on a card can take longer to start than later ones, because the graphics driver builds the card's programs then and keeps them. |
| `--device auto: ...` | Where the tests run, and if not on the card, the reason in one line. |
| `sieve A .. B: ...` | One stage of the sieve. The sieve stops when removing a candidate costs more than testing it. |
| `depth ...: N survivors of ..., expected E tests per twin` | The sieve is finished. N candidates are left; on average one find comes every E tests. The last word is the kind's own: twin, prime, pair, triple, chain or bi-twin. |
| `tests X ..., R tests/s, ..., expected time to next ... ~S s` | Progress, about every 30 seconds: how many tests, the rate, and the average time to the next find at that rate. |
| `twin proven: ...` (or `prime proven:`, `pair proven:` and so on) | A find was proved, and its certificate written and checked again. |
| `this session: N tests in T s of testing ...` | New in 1.1.0. At the end of a session: its tests, the seconds of testing and their rate, and the seconds spent proving finds. |
| `stopped: ...` | Why the hunt stopped and where its record is. |

The user guide, section "First run on the command line", has the complete table of lines.

## When it finds a prime

Every find is proved by the program before it is shown, and the **Running** screen shows a notice with a button
to show it. A certificate is written to the folder `certs` in the results folder, and `kt` checks it again at
once. A certificate that fails its own re-check is renamed `.cert.failed` and the find is listed as rejected.

**What the certificate is.** A short text file. It holds the numbers each proof needs, so that the proof can be
repeated. From 1.1.0, after the proof it names the prime, written out as a formula with its values (for example
`3*2^954-1`), and then the settings of the hunt that found it: its name, kind, the size asked for, the seed, the
range, the sieve depth, the arithmetic, the device, the threads, and how many tests and seconds the hunt had
run when it made the find. A certificate written by **Prove a number** says that no hunt made it. The lines
about the hunt are information; nothing in the proof rests on them.

A certificate written by 1.1.0 needs the checkers of 1.1.0. The `kt recheck` and `recheck_cert.py` of 1.0.0 and
earlier refuse it. Certificates written before 1.1.0 are read and checked as before.

**Where it is.** In the results folder, under `certs`. On Windows the window's folder is `kt-results` in your
Documents folder unless you chose another one; on Linux it is `~/kt-results`. The **Open folder** and **Open the
results folder** buttons open it. The file name starts with the hunt's name.

**How to check it.** Open the find in **Hunts and finds**, then **Finds**, and press **Check again**. It repeats
every proof from the certificate twice: with kt's own checker, and with the separate checker `recheck_cert.py`,
a small Python program that shares no code with `kt`. The result is kept, and the Finds list shows "Checked
again". If Python 3 is not found, the window says so; kt's own check still runs. On the command line,
`recheck_cert.py` takes the certificate's file name; see the user guide, section "Checking a result
independently".

**Telling others.** `kt` sends nothing anywhere. Nobody learns of your find unless you say so. The find's page
offers **Text for reporting this find**, ready to copy. Before you tell anyone, check the certificate and keep
the hunt's record (`<tag>.json`) and the certificate together. The user guide, section "Reporting a find",
says where to report a find or a problem to the author of `kt`.

## Stopping and continuing later

- **Stop** (on Running, or on the hunt's row in Hunts and finds). The hunt finishes its current batch, writes
  its record and ends. On the command line Ctrl+C does the same.
- **Pause** does the same as Stop, and **Resume** starts the hunt again from where it was saved, with the same
  settings.
- **Continue** (Hunts and finds). Goes on with a stopped hunt. Only the stop rules, the device, the threads and
  low priority can change. The range and method must stay as they were; otherwise the hunt refuses and changes
  nothing.
- The record is also saved about every 60 seconds, so after a power cut little is lost.
- **Closing the window does not stop a hunt.** Hunts are programs of their own. Open the window again to see
  them. When no window has been open for a while, the page's server ends by itself (10 minutes unless you change
  it in Settings); hunts go on. If the page says "kt is not running", start `kt` again.
- Hunts do not continue by themselves after a shutdown, and nothing starts at log-in. After you restart the
  PC, continue each hunt from Hunts and finds.

See the user guide, section "Stopping and resuming".

## Common questions

**How long will it take?** Nobody can say, because finds come by chance. **Before you start** gives the average
time per find from the speed of your own PC, and **Expected time to the next find** shows the same figure while
a hunt runs. The real wait can be a small part of it, or several times it. At large sizes the average is years:
on the test PC of the user guide, twins of 200,700 digits on the graphics card were expected to take about 12
years each, and twins of 500,000 digits about 860 years. Start small to see a find made and proved on your own
PC.

**Can I use the PC meanwhile?** Yes. Leave **Run at low priority** ticked: other programs get the processor
first, and when nothing else needs it the hunt runs at full speed. You can also give the hunt fewer processor
threads, which leaves more of the PC free and makes the hunt slower.

**Does it use the internet?** No. `kt` makes no network connections. The window is a page served on your own PC
only (at the address 127.0.0.1, which no other computer can reach), and it loads nothing from the internet.
`kt` makes no automatic check for updates.

**What if it stops with an error?** Read the message; it says why. The user guide, section "Troubleshooting",
lists the usual ones. The most common:

- *The window does not open.* `kt gui` prints the page's address; open it in a browser on the same PC.
- *The window says "kt is not running".* The page's server has ended. Hunts go on. Start `kt` again.
- *Check again says the separate checker did not run.* It needs Python 3 and `recheck_cert.py` beside the
  program. `kt`'s own re-check runs either way.
- *No graphics card found.* Install or update the graphics driver from the card's maker, since that driver
  provides OpenCL. Or carry on with the processor, which is fine.
- *A failed check.* Do not trust results from that card until it is understood. Update the graphics driver, make
  sure the card is not overclocked or overheating, run **Check this device** again, and meanwhile use the
  processor. The user guide asks you to report it.
- *"tag ... exists with other settings".* You changed the range, kind or method of an existing hunt. Use a
  new name for the hunt.
- *"tag ... is locked by process ...".* Another run of this hunt is going on this PC. Stop it first, or use
  another name.
- *The hunt ends with "no next window" and no find.* Every candidate of the band of this size has been tested.
  Try another size.

## Glossary

- **Base (b).** The number that is multiplied by itself in the "powers of a base" forms.
- **Batch.** A group of tests run together. A hunt finishes its current batch before it stops.
- **Certificate.** A short text file that holds what is needed to check a proof again.
- **Check (Gerbicz check).** A check inside a fast test that catches calculation errors.
- **Device.** Where the tests run: the processor or a graphics card.
- **Digits.** The number of figures of a number in ordinary decimal form; `kt` measures size in digits.
- **Find.** A number (or group of numbers) of the chosen kind that was proved prime.
- **Graphics card.** A card whose driver provides OpenCL can run most of the tests. It is optional.
- **Hunt.** One run of the search, with its own name (tag), settings, record and certificates.
- **Kind.** What a hunt looks for: twin primes, single primes of a form, and so on. There are 20.
- **Level (n or m).** A fixed exponent shared by a whole hunt.
- **Low priority.** A way of running the hunt so that other programs get the processor first.
- **Prime.** A whole number above 1 that only 1 and itself divide exactly.
- **Proof.** A calculation that shows for certain that a number is prime.
- **Record.** The file `<tag>.json` in which a hunt keeps its settings, counts, position and finds. It is also
  what lets a hunt continue.
- **Results folder.** The folder where a hunt writes its record, certificates and log.
- **Seed (Starting point).** A number that picks where in the range the search starts and in which order it
  tests.
- **Sieve.** A quick first pass that removes candidates with a small factor.
- **Survivor.** A candidate that is left after the sieve.
- **Tag.** The name of a hunt, used for its file names.
- **Test.** A fast calculation that says whether a number is very probably prime; not a proof.
- **Threads.** The parts of the processor the hunt may use at once.
- **Twin primes.** Two primes that differ by 2.
- **Window (of a range).** A range of candidates that a hunt sieves and tests; when every survivor of it is
  tested, the hunt goes on to the next window by itself where it is allowed to.
