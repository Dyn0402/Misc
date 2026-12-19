# Getting a better free seat at Transavia online check-in

Worked on 19-20 December 2026 (Paris Orly to Thessaloniki). Two people on separate bookings were both offered
middle seats. They ended up in 23C and 23D, across the aisle from each other, without paying.

## How the seat offer works

Transavia assigns a free seat during online check-in. The seat is shown at the "Seats" step. Check-in becomes final
only after the next step ("Check"), when the declarations are ticked and "Next" is pressed. Therefore you can look at
the offered seat, leave, and come back later for another offer.

The offered seat is held for a while. Coming back too soon shows the same seat again. This is what we saw in the app:

| Time | Offered seat | Time since the previous look |
|---|---|---|
| 22:53 | 20B | |
| 22:56 | 20B | 3 min |
| 23:25 | 8E | 29 min |
| 23:48 | 8E | 22 min |
| 00:18 | 23D | 30 min |

Both gaps of 29-30 minutes gave a new seat, and both shorter gaps did not. The hold therefore appears to last between
22 and 29 minutes. This is one evening on one flight, so the number is not certain. We also do not know whether
looking again renews the hold.

While the app was being offered seats, the website showed no seat ("Select a seat") and displayed 20B as unavailable.
The likely reason is that the app session was holding it, but we did not test this.

## Procedure

1. Add any baggage first. Nothing can be changed after check-in.
2. Check in the first person as soon as they are offered an acceptable seat (aisle or window).
3. For the second person, open check-in, go to the Seats step, and read the offered seat.
4. If the seat is not wanted, close with the X. Do not press "Next" on the Check step.
5. Wait 30 minutes without opening that booking on any device, then repeat from step 3.
6. When a good seat is offered, check the name, the seat and that there is no charge, then finish.
7. Set a deadline, and accept whatever seat is offered then. The emails disagree on when online check-in closes
   (1 hour or 40 minutes before departure), so be checked in well before that.

Use one device throughout. The app worked better than the website.

## Doing it with Claude

- Connect the phone by USB with USB debugging on, unlocked, with Developer options > Stay awake.
- `./ui.sh` lists the text on the screen, and `./ui.sh X Y WAIT` taps and then lists it.
- `ui.sh` was tidied up after the phone was unplugged, so this version has not been run on a phone yet.
- App package: `com.mttnow.droid.transavia`. Tap positions below are for a 1080x2424 screen (Pixel 10a) and may move
  when the app changes, so read the listing before each tap.

| Step | Tap |
|---|---|
| Check-in tab | 756 2298 |
| Check-in button on the card with "0/1 passengers checked-in" (when it is the first card) | 540 1545 |
| Proceed to check-in (wait 11 s) | 540 2256 |
| Check in, on the Passengers step (wait 11 s) | 858 2043 |
| Close without accepting | 95 289 |

- Schedule the check every 30 minutes in the session. The computer and the session must stay on.
- Give the rules up front: which seats to accept, no payment, permission to tick the declarations, and the deadline.

## Limits

- The seat is luck. The second person saw 20B, 8E and then 23D.
- Transavia's terms restrict automated use of its site and app. This was a handful of looks at our own bookings.
  Read the terms before building anything on it:
  <https://www.transavia.com/en-EU/conditions/services-access-and-distribution/>
