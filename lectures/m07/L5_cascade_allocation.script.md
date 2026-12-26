# m07.L5 Cascaded loops and allocation

## open | Four propellers and a window

[open.1 | normal | -]
A small drone hangs in the air in front of you. You want it to fly to the window, three metres to the right. That's a simple wish, isn't it?

[open.2 | normal | -]
Now look at what the drone can do. It has four propellers, and all four push in the same direction. Upwards. There's no propeller that pushes to the right.

[open.3 | normal | -]
So how does it get to the window? It has to lean. When the whole drone leans to the right, the push leans too, and a part of it now points to the window.

[open.4 | normal | -]
But to lean, it has to turn. To turn, it needs a torque. And a torque only comes from one place. Some propellers have to push harder than the others.

[open.5 | question | -]
So your wish is go to the window. And what arrives at the end is four numbers, one for each motor. How do we get from the one to the other?

[open.6 | key | -]
By the end of this lecture, you'll know how to split one hard job into a chain of easy ones. You'll know how far apart in speed the parts of this chain have to be. You'll know how four propellers share the work. And you'll know what to give up when a motor cannot give more.

## chain | A captain and a helmsman

[chain.1 | normal | -]
Think of a big ship. On the bridge, there's a captain. The captain looks at the map, and says, steer north west. The captain doesn't touch the wheel.

[chain.2 | normal | -]
At the wheel, there's a helmsman. The helmsman doesn't look at the map. There's only the compass, and the order. A wave pushes the ship to one side, and the helmsman corrects it at once. The captain doesn't even notice.

[chain.3 | normal | -]
So there are two jobs, and two speeds. The captain thinks slowly, and far ahead. The helmsman is quick, and thinks only about the next moment. And what goes from one to the other is an order. A number that should be reached.

[chain.4 | normal | FBS §1.5, pp. 1-16 to 1-17, Fig. 1.13]
In control, we call this a cascade. Loops inside loops. Many electric drives work like this. The outer loop cares for the position, and it gives an order to the loop for the speed. And this one gives an order to the loop for the current.

[chain.5 | normal | PX4 Guide, "Controller Diagrams"]
And drones work like this too. In P X four, a flight software that everybody can read, there are four loops. Position, velocity, attitude, and rate. Each loop gives its order to the next one.

[chain.6 | normal | -]
Let's follow our wish down the chain. You're too far to the left, so fly to the right. For that, lean by ten degrees. For that, turn, with thirty degrees per second. And for that, give me this torque.

[chain.7 | question | -]
In the last lecture, one rule did all of this in a single step. It took the attitude error and the turning speed, and gave us the torque. That worked. So why should we cut it in two?

[chain.8 | key | -]
A cascade is a chain of loops. The outer loop is slow and gives orders. The inner loop is fast and carries them out.

## split | Four good reasons

[split.1 | normal | -]
Here's the cut. The outer loop looks at the attitude error, and orders a rate. Turn that way, this fast. The inner loop compares this order with the real rate, and orders the torque.

[split.2 | normal | -]
The first reason is the sensor. There's a gyro on board, and a gyro measures exactly what the inner loop needs, the rate. It measures it directly, and hundreds of times per second.

[split.3 | normal | M&C §12.2.1.1, p. 440]
You could also get the rate from the attitude. Take two attitudes, and divide the difference by the time between them. But this makes the noise bigger. And the shorter the time, the worse it gets.

[split.4 | normal | -]
Let's look at an example. The attitude has a noise of only zero point zero five degrees. You measure two hundred times per second, and you take the differences. Then the noise in the rate is fourteen degrees per second. The real motion here is about as big. You can hardly see it.

[split.5 | normal | FBS §1.5, p. 1-17]
The second reason is the wave that hits the ship. A gust of wind pushes on a propeller. The rate changes first, long before the attitude has gone wrong. The inner loop sees that, and corrects it right there.

[split.6 | normal | FBS §1.5, p. 1-17]
The third reason is your own life. You don't have to tune everything at once. You start with the inner loop, until it's good. Then you close the next one around it. And if you change the motors later, you only repair the inner loop.

[split.7 | normal | -]
And the fourth reason. There's an order in the middle, and you can limit an order. Never faster than this. Do you remember our satellite with the weak wheels? It flew almost sixty degrees past its target, because it started to brake too late.

[split.8 | normal | -]
We take the same satellite, with the same weak wheels. But now it has two loops, and the outer loop may never order more than four degrees per second. The satellite turns, slows down in time, and stops. No swing past the target, and it's there after one minute. Before, it took nearly two.

[split.9 | plain | -]
That's strange, if you think about it. We gave it a speed limit, and it arrives earlier. But you know that from the bicycle. If you can stop, you don't have to come back.

[split.10 | key | -]
The order between the loops is a rate. The gyro measures it directly, disturbances are caught early, you tune one loop after the other, and you can set a speed limit.

## inner | The fast one first

[inner.1 | normal | -]
So let's build it, from the inside to the outside. The inner loop gets an order, a rate. It measures the real rate, and there's a P I controller, just like in lecture two.

[inner.2 | normal | -]
You also know how to judge it. Draw the open loop, over the frequency. Where the curve crosses one, that's the crossover, and that's the speed of the loop.

[inner.3 | normal | FBS §12.1, pp. 12-3 to 12-4]
Now close the loop, and ask what comes out for an order that goes in. At low frequencies, the loop gain is very large. So the closed loop is almost exactly one. You order ten degrees per second, and you get ten degrees per second.

[inner.4 | normal | FBS §12.1, p. 12-4]
At high frequencies, the loop gain gets small, and nearly nothing comes out. If you order faster than the loop can work, nobody follows. The limit between the two is about at the crossover.

[inner.5 | question | -]
Now put yourself in the place of the captain, the outer loop. As long as your orders are slow, what do you notice of the helmsman, of the waves, and of the motors?

[inner.6 | normal | FBS §1.5, p. 1-17]
Nothing. You say a rate, and the rate is there. All the difficult things have disappeared into one box, and on the box, there's a one. For the outer loop, only one thing is left. A rate becomes an angle, and that's an integrator.

[inner.7 | normal | -]
And an integrator is the nicest plant there is. A single gain is enough. If the angle is wrong by one degree, order k degrees per second. The larger k is, the faster the outer loop. Its crossover is simply k.

[inner.8 | normal | -]
Let's test that with numbers. The inner loop has a speed of forty radians per second, and k is four. If the box were really a one, the crossover would be at four. With the real inner loop, it's at three point nine eight. You cannot see the difference.

[inner.9 | key | -]
Inside its speed, a closed loop is almost a one. So for the outer loop, the inner loop disappears, and only an integrator is left.

## apart | Keep your distance

[apart.1 | normal | -]
But all of this hangs on one small word. As long as your orders are slow. What happens when the captain gets impatient?

[apart.2 | normal | -]
The captain shouts, left. The ship starts to turn, but that takes time. The captain sees no change, and shouts, more left. Now the ship turns quickly, and it's already too far. Right, right! And the ship swings from one side to the other.

[apart.3 | normal | -]
Nobody made a mistake at the wheel. Every order was carried out. But the orders changed faster than the ship could follow.

[apart.4 | normal | -]
Let's look at that in our loop. The gain of the outer loop stays at four. We only change the speed of the inner loop. First, it's ten times faster than the outer one. The angle goes to its target, quietly.

[apart.5 | normal | -]
Now the inner loop is only two times faster. The angle goes a little bit too far. And when both have the same speed, it goes clearly too far, and comes back.

[apart.6 | normal | -]
And if the inner loop is even slower than the outer one, they fight. The angle swings, and it takes a long time until there's peace. And notice that we didn't touch the outer loop at all.

[apart.7 | question | -]
So how far apart should they be? Is there a number that you can remember?

[apart.8 | normal | FBS §12.6, Example 12.9, pp. 12-27 to 12-28]
There's an example in the book, an aircraft that can hover. For the position, they want a speed of one radian per second. For the loop inside, the roll angle, they take ten. A factor of ten. And they say clearly that the simple picture is only an assumption, and that you have to check it at the end.

[apart.9 | normal | -]
With a smaller factor you lose damping. How much exactly? That's your derivation, number eight. Take the simple model of the inner loop, close the outer loop around it, and you'll find a good old friend from lecture one.

[apart.10 | normal | -]
Then why not make the inner loop a hundred times faster? Because of the motors. A propeller needs some time to change its speed. This lag costs phase, as you know from lecture two, and it sets the limit for the innermost loop. Every loop outside has to be slower than that.

[apart.11 | normal | -]
So in practice, you work like this. First the rate loop, as fast as the motors allow, and with a healthy margin. Then you look at what the closed loop really does. Only then you choose k, well below that. And at the end, you test the two together, because the one in the box was only an assumption.

[apart.12 | plain | -]
So the motor decides how fast the rate loop can be. The rate loop decides how fast the attitude loop can be. And the attitude loop decides how fast you get to the window.

[apart.13 | key | -]
The outer loop has to be clearly slower than the inner one. A factor of ten is comfortable. If they come close to each other, they start to swing.

## props | Four that only push

[props.1 | normal | -]
Our chain now ends with a torque, and with a total thrust that carries the drone. But a motor doesn't understand torque. It only understands, push this hard. So let's look at the drone from above.

[props.2 | normal | -]
Four arms, like an X, and a motor at the end of each. The front is at the top of this picture. So there are two motors in front and two at the back, two on the left and two on the right.

[props.3 | normal | Lee et al. (arXiv:1003.2005) §II, p. 2]
Each propeller pushes straight up, out of the plane of the drone. If you add up all four, that's the total thrust. It always points along the same axis of the body, however the drone leans.

[props.4 | normal | -]
Now the torques. A push at the end of an arm is a lever, like a child on a seesaw. If the two motors on one side push harder than the two on the other side, the drone tips over to the weaker side. That's roll. With front and back, it's pitch.

[props.5 | normal | -]
You know the formula from Module two. The torque is the arm, cross the force. The arm goes from the middle to the motor, and the force is the thrust. In the notebook, you'll work this out for all four motors.

[props.6 | question | -]
So we can go up, and we can tip in two directions. But the drone should also turn on the spot, to look at something else. All four push straight up. Where should this torque come from?

[props.7 | normal | Demirbilek (arXiv:2202.07021) §II, p. 1]
It comes from the air. A propeller doesn't only push. It also has to fight its way through the air, and the air holds it back. That's drag. More speed gives more thrust, and in the same way, it gives more drag.

[props.8 | normal | Lee et al. (arXiv:1003.2005) §II, p. 2]
So every propeller also twists the drone a little, about the vertical axis. And this twist is proportional to its thrust. We call the factor k yaw. The direction depends on which way the propeller spins.

[props.9 | normal | Lee et al. (arXiv:1003.2005) §I, p. 1]
Now you see why two of them spin one way, and two spin the other way. When all four push equally, the twists cancel, and the drone stands still in the air. If all four turned the same way, it would spin like a carousel.

[props.10 | normal | -]
And if you want to turn, you make one pair a bit faster, and the other pair a bit slower. The total thrust stays the same, and nothing tips over. But the twists don't cancel any more. Which pair is it for which direction? Find that out yourself, it's part of your work.

[props.11 | key | -]
Differences between left and right give roll. Differences between front and back give pitch. And differences between the two directions of spin give yaw.

## mixer | Four in, four out

[mixer.1 | normal | -]
Let's count. We have four motors, so there are four numbers that we can choose. And what we want is also four numbers. The total thrust, and three torques.

[mixer.2 | normal | Lee et al. (arXiv:1003.2005) §II, p. 2, Eq. (1)]
Each of the four results is a simple sum. A bit of motor one, a bit of motor two, and so on. No squares, no angles. So it can be written as a matrix, four by four, and this matrix is called the mixer.

[mixer.3 | plain | -]
The name fits. Think of a tap with one handle for hot water, and one for cold. You don't want hot or cold. You want warm, and a lot of it. So you have to translate your wish into the two handles.

[mixer.4 | normal | -]
The matrix goes from the motors to the thrust and the torques. But we need the other direction. We know what we want, and we ask for the motors. So we need the inverse.

[mixer.5 | question | -]
Can we be sure that there is an inverse? What would have to go wrong, so that there's none?

[mixer.6 | normal | -]
There would be a wish that the motors cannot make. If k yaw were zero, for example, no propeller could twist the drone, and there would be no way to turn it. Or if all the motors sat on one line, you couldn't tip it to both directions. With an X and real propellers, all four wishes are possible.

[mixer.7 | normal | -]
And there's a second good thing. The four wishes don't disturb each other. If you ask for more roll, some motors go up, and others go down, by the same amount. The total thrust stays as it was, and so do pitch and yaw.

[mixer.8 | normal | -]
In your derivation, number seven, you'll build this for our X, and turn it around. Be careful with the signs. The z axis of our drone points down, and the thrust points up. That's where most mistakes are made.

[mixer.9 | key | -]
The mixer is one matrix. It translates four motors into one thrust and three torques. Its inverse translates your wishes into four motors.

## weak | The weak one

[weak.1 | normal | -]
So on paper, all four wishes are equal. But they aren't equally easy. Let's look at a real drone, from a well known paper.

[weak.2 | normal | Lee et al. (arXiv:1003.2005) §VII, p. 7]
Its arms are thirty one and a half centimetres long. That's the lever for roll and pitch. And its factor k yaw is eight millimetres.

[weak.3 | question | -]
Both are lengths, so we can compare them. What do these two numbers tell you?

[weak.4 | normal | -]
Take one motor, and push a little harder. The torque that tips the drone is this little bit, times thirty one and a half centimetres. The torque for the yaw turn is the same little bit, times eight millimetres. That's thirty nine times less.

[weak.5 | plain | -]
It's like opening a heavy door. For roll and pitch, you push at the handle. But for the yaw turn, you have to push right next to the hinge.

[weak.6 | normal | -]
So for a little bit of yaw, the motors have to work hard. One pair goes far up, and the other one goes far down. And that brings us to the next problem. A motor cannot go up forever.

[weak.7 | key | -]
Yaw is weak, because its lever is only a few millimetres. A small yaw torque needs large differences between the motors.

## full | When a motor is full

[full.1 | normal | -]
In our model of the drone, a motor can only push, and it cannot push harder than its limit. Say, not less than zero point three newtons, and not more than six.

[full.2 | normal | -]
Now we send an order. A lot of thrust, some roll, some pitch, and a bit of yaw. We ask the inverse of the mixer, and it gives us four numbers. Three of them are fine. But one motor should push with six point eight newtons.

[full.3 | question | -]
It cannot. The simplest idea is to give this motor its six newtons, and leave the others as they are. What's wrong with that?

[full.4 | normal | -]
You only wanted to cut a little bit. But this motor worked for all four wishes. So now, all of them are wrong. In our example, only about half of the roll is left, and only a third of the pitch. The drone leans less than you wanted, and in a different direction.

[full.5 | normal | -]
And you don't even notice it, because nobody has decided that. It just happened. It's much better if we choose what we give up.

[full.6 | question | -]
So let's choose. You have thrust, roll, pitch, and yaw. What does the drone need most, and what can wait?

[full.7 | normal | Lee et al. (arXiv:1003.2005) §II, p. 2]
Think about where the thrust points. It always points along the axis of the body. Roll and pitch tilt this axis, so they decide where the drone flies, and if it falls. Yaw only turns the drone around this axis. The thrust still points in the same direction.

[full.8 | normal | PX4 parameter reference, MC_YAW_WEIGHT]
So yaw can wait. If the drone looks at the window a second later, nothing happens. P X four thinks the same way. Its manual says that yaw isn't critical for hovering or for finding the way, and that it's weak anyway. So it gets a lower priority.

[full.9 | normal | -]
This gives us a simple plan. First, make sure that the total thrust is possible. Then try the whole order. If it fits, take it. If not, keep the thrust, the roll and the pitch, and turn the yaw down, only as much as needed.

[full.10 | normal | -]
In our example, about half of the yaw remains. The full motor is now exactly at its limit. And the thrust, the roll and the pitch are exactly what we ordered.

[full.11 | normal | -]
And if it still doesn't fit, even without any yaw? Then the roll and the pitch have to shrink too, but both by the same factor. So the drone tips more slowly, but in the right direction. You know that idea from the torque of the satellite.

[full.12 | key | -]
When a motor is full, choose what you give up. Yaw goes first. Roll and pitch come last, and they shrink together.

## empty | When a motor should pull

[empty.1 | normal | -]
There's also the other end. Imagine that the drone comes down quickly. The thrust is low, and all the motors are nearly off. And just now, a gust tips it over.

[empty.2 | normal | -]
To correct that, one side has to push more, and the other side less. But the other side is already almost at zero. Less than nothing isn't possible. A normal propeller cannot pull.

[empty.3 | question | -]
You have two choices, and both have a price. Can you see them?

[empty.4 | normal | PX4 Guide, "Airmode & Mixer Saturation"]
The first one is to keep the thrust, and correct less. The drone comes down as you want it, but it stays tipped for longer. And with no thrust at all, it cannot correct anything.

[empty.5 | normal | PX4 Guide, "Airmode & Mixer Saturation"]
The second one is to raise all motors together, until the weakest one is just at zero. Now there's room for the full correction. But the drone gets more thrust than you ordered. P X four calls this air mode.

[empty.6 | normal | PX4 Guide, "Airmode & Mixer Saturation"]
And that has a price too. If the attitude loop is badly tuned, and swings all the time, it asks for corrections all the time. Then the thrust is raised all the time. And the drone climbs, although you've told it to come down.

[empty.7 | plain | -]
So there's no perfect answer, only a decision. And decisions like that belong in your design, written down, and tested. In the project, you'll compare the two.

[empty.8 | key | -]
At the lower end, you can correct less, or you can raise the thrust to make room. Both have a price. So decide it on purpose.

## recap | What stays

[recap.1 | normal | -]
Let's look back at our wish. Go to the window. It went down a chain of loops, and each loop gave an order to the next one, faster and faster, down to the motors.

[recap.2 | normal | -]
Inside its speed, the inner loop disappears. But only if the outer loop keeps its distance. A captain who's too impatient makes the ship swing.

[recap.3 | normal | -]
Then came the mixer. Four motors, four wishes, one matrix. Yaw is the weak one, and so it's the first one that has to wait when a motor is full.

[recap.4 | normal | -]
And with that, Module seven is complete. You can describe a system with a matrix. You can shape a loop, and read its margins. You can feed back a whole state, point a satellite, and split a hard job into easy ones.

[recap.5 | plain | -]
Now it's your turn. In the notebook, you'll tune the two loops, build the mixer, and write the plan for the full motors. Then there's the project, and at the end, a real drone on a test stand, if you like.

[recap.6 | plain | -]
In the next module, we leave the drone, and go back to space. We know how to point a spacecraft. Now we want to send it somewhere else. How much fuel does that cost, and which way is the cheapest? See you there.
