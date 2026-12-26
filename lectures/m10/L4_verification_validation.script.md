# m10.L4 Verification and validation

## open | Thirty seven seconds

[open.1 | normal | Ariane 501 report, Foreword; §1.1]
It's the fourth of June, nineteen ninety six. A new rocket stands on its launch pad in French Guiana. It's the very first flight of Ariane five. The engines start, it lifts off, and for more than half a minute, everything looks perfect.

[open.2 | normal | Ariane 501 report, §§1.1, 2.1]
Then, thirty seven seconds after the engine start, it suddenly turns to the side. The air tears it apart, and it blows itself up. Until then, every part of the rocket had worked as planned. The trouble came from the box that tells the rocket where it's pointing.

[open.3 | normal | Ariane 501 report, §2.1]
In this box, a large number had to be squeezed into a small space. It's a bit like the clock in the last lecture. The number didn't fit, the program stopped, and the box switched itself off. There was a second box, as a backup. It had the same program. It had failed just before, for the same reason.

[open.4 | question | Ariane 501 report, §2.2]
You'd think that this was a box that nobody had tested. But it came from the rocket before, from Ariane four, and there it had worked well. So how can a tested box fail like this?

[open.5 | normal | Ariane 501 report, §§2.1, 2.3]
Because the new rocket flies another path. It gets fast to the side much earlier than the old one. And that was written nowhere. The list of what the box must be able to do didn't contain the new path. So each test on the list was passed. The list was wrong.

[open.6 | normal | -]
Now think of our drone. At the end of the last lecture, I asked you what a hundred good flights in the simulator are worth. You see now that there are two questions in there. Were a hundred flights enough? And were they flights in the right world?

[open.7 | key | -]
By the end of this lecture, you'll know the difference between verification and validation. You'll be able to write a sentence that can be tested. You'll know how to throw dice for a hundred drones. And you'll be able to say how sure you are, with a number.

## two | Two questions

[two.1 | normal | -]
You bake a cake from a recipe. At the end, you can ask two questions. Did I do everything that's in the recipe? And, does it taste good? You can say yes to the first one, and no to the second. Then the recipe was bad.

[two.2 | normal | NASA SE Handbook, §5.4, p. 116]
Engineers have two words for that. The first one is verification. Was the product done right? You have a list of requirements, and for each one, you show that it's met.

[two.3 | normal | NASA SE Handbook, §5.4, p. 116]
The second word is validation. Was the right product done? You put it into the world in which it has to work, and you look if it does what people need. The list doesn't help you here. The list itself is on trial.

[two.4 | question | -]
So, the box in the rocket. Which of the two was missing?

[two.5 | normal | Ariane 501 report, §2.3]
Validation. The box did what its list said. But nobody had put it into the world of the new rocket. There had been a plan to test it together with the simulated flight. That was dropped, for reasons that sounded good. The report says, that test could have found the fault.

[two.6 | normal | Gundy-Burlet 2013, §III, p. 3]
A simulator has the same two questions. Does the program solve our equations correctly? That's verification, and you did it in the first lecture of this module, with the falling drone, and with the energy. And, do the equations describe the real drone? That's validation.

[two.7 | question | -]
You run a thousand simulated flights, and all of them are good. Have you validated your drone?

[two.8 | normal | Hanson & Beard 2010, §1.2, p. 5; §3, p. 19]
No. You've checked the pilot, inside of your model. If the model has forgotten the wind, then all thousand flights have forgotten the wind. Only a comparison with real flights can tell you if the model is any good. A thousand flights in the wrong world are one mistake, a thousand times.

[two.9 | key | -]
Verification asks, did we follow the list? Validation asks, does it work in the real world? You need both, and you should never mix them up in a report.

## words | A sentence that you can test

[words.1 | normal | -]
Let's start with the list. Somebody gives you a requirement. The drone shall hover precisely. That sounds good, and everybody in the room nods.

[words.2 | question | -]
You're the one who has to test it. The drone hovers in front of you, and it moves a little. Did it pass?

[words.3 | normal | NASA SE Handbook, App. C.4, p. 239]
You cannot say. For one person, it's precise. For another one, it isn't. NASA has a list of words that you cannot test. Easy, fast, safe, robust. And all those words with l y at the end. Quickly, easily, clearly. Precisely is one of them.

[words.4 | normal | NASA SE Handbook, App. C.2, p. 236; App. C.4, p. 239]
So we write it again. In hover, at a height of one metre, with the normal noise of the sensors, the drone shall stay within ten centimetres on each axis, from the third second on. Now there's a number, and a limit. There's a condition, and a time. Now you can say yes or no.

[words.5 | normal | -]
Look at how much work is in this one sentence. Somebody had to decide on ten centimetres. Why not five? Why not fifty? Perhaps because the landing place is that small. A good requirement has a reason, and it's good to write down the reason, too.

[words.6 | normal | NASA SE Handbook, §5.3, p. 108]
Next to each requirement, you write how you'll check it. There are four ways. You can inspect it, that means, you look. There shall be a red flag on the safety pin. So you go there and look if there's a red flag.

[words.7 | normal | NASA SE Handbook, §5.3, p. 108]
You can demonstrate it. The pilot shall reach all the switches. So a pilot sits down and reaches for them. You can test it, with instruments, and you write down detailed data. And you can analyse it. That means, you calculate it.

[words.8 | question | -]
Our simulator flies the drone for a thousand runs. Is that a test, or is it an analysis?

[words.9 | normal | NASA SE Handbook, p. 108; p. 142]
It's an analysis, however real it looks. Nothing has moved but numbers. That's not an insult. An analysis can look at a thousand cases, and a test cannot. So people often do both. The computer checks all the cases, and then a few important ones are really flown.

[words.10 | key | -]
A good requirement has a number, a limit and a condition. And next to it, there's the way in which you'll check it.

## links | No gaps, and no orphans

[links.1 | normal | -]
A small drone has twenty or thirty requirements, and perhaps more tests. A satellite has many more. Then you need a table, or you get lost. In each row, there's a requirement. In each column, there's a test. And where a test checks a requirement, you make a mark.

[links.2 | question | -]
Look at this table for a moment. Four requirements, four tests. Two things are wrong. Do you see them?

[links.3 | normal | -]
Look at the third row. There isn't a single mark. That's a requirement that nobody tests. It's called a gap. Everything is green, and there's a hole in the middle. Without the table, you wouldn't notice it, because no test fails.

[links.4 | normal | -]
And look at the last column. That's a test that belongs to no requirement. It's called an orphan. Is that bad? Either you don't need it, and it costs time. Or it's important, and then somebody has forgotten to write down a requirement. In both cases, you want to know.

[links.5 | normal | NASA SE Handbook, §6.2.1.2.2, p. 152]
This is called traceability. You can follow the lines in both directions, from the requirement to the test, and back. Then, when somebody changes a requirement, you know at once which tests you have to look at again.

[links.6 | normal | Gundy-Burlet 2013, §VI, p. 5]
Nobody wants to keep such a table by hand. The team of the moon probe Ladee used a simple trick. The names of the files followed fixed rules. So a program could collect everything that belongs together, and write a list of all the tests that should exist. You'll write such a program, too.

[links.7 | normal | -]
But remember the rocket. The table can be perfect, without a gap and without an orphan, and the list can still be wrong. The table only answers the first of our two questions.

[links.8 | plain | -]
Every requirement needs a test. And every test needs a requirement.

## dice | Forty drones out of the box

[dice.1 | normal | -]
Now we come to the flights themselves. In the simulator, our drone weighs eight hundred grams. Exactly. All motors are as strong as in the data sheet. Exactly. Such a drone doesn't exist.

[dice.2 | normal | Hanson & Beard 2010, §1.2, p. 5]
Each real drone is a little different. The glue is a bit heavier. The battery is a bit older. In the real world, nothing is ever quite fixed. So one perfect flight with perfect numbers says very little. It says, my drone flies if everything is as in the data sheet.

[dice.3 | question | -]
So what can we do? We cannot build a hundred drones. And we don't know how the real one will differ from the data sheet.

[dice.4 | normal | Hanson & Beard 2010, §1.1, p. 4]
We throw dice. Before each flight, the computer rolls a new drone. A little heavier, or a little lighter. Motors a bit stronger, or a bit weaker. Then it flies this drone, and we write down what happens. And then the next one. It's called a Monte Carlo simulation, after the casino. NASA did it for its Ares rockets, with engines, air and wind.

[dice.5 | normal | Hanson & Beard 2010, §2.3.3 and §2.4, p. 14]
But what kind of dice? You ask the people who know the part. How much does the weight of our drones really differ? If they've measured it, you may know the bell curve. If all they can tell you is, not more than ten percent, then you take dice where each value in this range is equally likely. That's usually on the careful side, because the edges come up as often as the middle.

[dice.6 | normal | -]
And one thing you know already. The dice are only for the simulator. The pilot doesn't see them. He still believes in the data sheet. It's the wall between the two worlds, from the lecture before the last one.

[dice.7 | normal | -]
Let's do it. We take only the vertical motion, so that we can see what happens. The mass can be up to ten percent off, and so can the thrust. The requirement says, in the first ten seconds, the drone shall never sink by more than thirty centimetres.

[dice.8 | normal | -]
First, let's test the edges, one after the other. The heaviest drone, with normal motors. It sinks by twenty three centimetres, and then the patient accountant pulls it up again. That's fine. Then a normal drone with the weakest motors. Twenty six centimetres. Fine, too.

[dice.9 | normal | -]
And now the dice. Forty drones, forty flights. Each line is one of them. Some rise a little, some sink a little. And all forty stay within the limit. All green.

[dice.10 | question | -]
Would you sign that? The drone meets the requirement, forty out of forty?

[dice.11 | normal | -]
Let's throw again. The same drone, the same rules, only other dice. This time, two of the forty sink too deep. And once more. Now it's four. We've changed nothing. The first time, we were just lucky.

[dice.12 | key | -]
One campaign is one throw of the dice. The number that comes out is itself a bit random. So we need two more things. We have to look at the failures, and we have to find out how sure we are.

## spread | What the failures tell you

[spread.1 | normal | Hanson & Beard 2010, §3, p. 19]
First, the failures. It's tempting to say, only two out of forty, that's not bad, let's go on. But the rule is clear. You look at each failed run, even if you're allowed to have some. A failure shows you a mistake in the simulator, or a weak point in your design. Both are a present.

[spread.2 | normal | Hanson & Beard 2010, §4.5, p. 29]
For that, you must be able to run exactly this flight again. The dice of a computer aren't real dice. They start with a number, the seed. The same seed gives the same dice, each time. So write down the seed, and you can bring back flight number seventeen whenever you like, and look inside.

[spread.3 | normal | -]
Now we throw four hundred drones, and draw each one as a dot. To the right, it's heavier. Further down, its motors are weaker. The green ones passed, and the red ones didn't.

[spread.4 | question | -]
Look at the red dots. What do they have in common?

[spread.5 | normal | -]
They're all in one corner. Heavy, and weak at the same time. A heavy drone alone is fine. Weak motors alone are fine. We tested that, at the edges, one after the other. But both together, that's too much. The worst drone sinks by more than fifty centimetres.

[spread.6 | normal | -]
That's what dice are good at. They try the combinations that you'd never think of. In our case, there are only two numbers, so you may have guessed it. A real drone has twenty. Then you won't guess it.

[spread.7 | normal | -]
And now you know what to do. You don't have to make everything better. You could ask for a scale, and send back each drone that's too heavy. Or you give the pilot a better idea of the weight. After that, you run the whole campaign again, and not only the runs that failed.

[spread.8 | question | -]
Here's another idea. Somebody in the meeting says, ten percent is much too careful. Let's take five. What happens?

[spread.9 | normal | -]
Everything turns green. Four hundred out of four hundred. The corner with the red dots is gone, because we don't throw that far any more. But the real drones haven't changed. If the real ones differ by ten percent, then some of them will still sink too deep. We only don't see it now.

[spread.10 | normal | Hanson & Beard 2010, §1.5, p. 8; §1.2, p. 5]
That's the most dangerous way to get a good result. If you put too little into the dice, too little comes out. NASA's guide warns of that, above all at the start of a project, when nobody knows the numbers well. If you aren't sure, take more, not less.

[spread.11 | key | -]
A campaign is only as honest as its dice. Look at each failure, keep the seed, and don't make the range smaller because the result looks nicer.

## sure | How sure are you?

[sure.1 | normal | -]
Now the second thing. We've had forty out of forty, then thirty eight, then thirty six. If we threw a million drones, we'd find the true number. We can do that here, because our little model is so fast. It's about ninety two out of a hundred. But with a real simulator, you have only your one campaign.

[sure.2 | question | -]
So imagine that you only have the third one. Thirty six out of forty. That's ninety percent. What do you write into the report?

[sure.3 | normal | -]
Ninety percent is your best guess. But you've seen how much it jumps. So the honest answer is a range. The true number is somewhere between here and there. That's called a confidence interval. But where are its ends?

[sure.4 | normal | Thulin 2013, §2.1, p. 3, Eq. (1); Hanson & Beard 2010, App. B.2, p. 60]
We turn the question around. Suppose the drone was really bad. Only sixty out of a hundred pass. Could such a drone reach thirty six out of forty? Hardly ever. So sixty percent isn't believable. Then we make the drone a little better, and ask again. Seventy? Still nearly never.

[sure.5 | normal | Thulin 2013, §2.1, p. 3, Eq. (1)]
We go on, until such a lucky result happens in two and a half of a hundred campaigns. That's the point where we say, all right, that could have been luck. Here, it's at seventy six percent. That's the lower end of our range.

[sure.6 | normal | Thulin 2013, §2.1, p. 3, Eq. (2)]
And the upper end works in the same way, only from the other side. How good can the drone be, so that four failures would be really bad luck? Here, it's ninety seven percent. So out of thirty six of forty, you get a range from seventy six to ninety seven.

[sure.7 | normal | -]
That's a shock the first time you see it. Forty flights in the simulator, and all that you can say is, the drone is somewhere between not so good, and very good. But that's all that forty flights can tell you.

[sure.8 | normal | Thulin 2013, abstract and §1, pp. 1, 2]
This recipe comes from Clopper and Pearson, and it's on the careful side. It promises ninety five percent, and that's a promise about the recipe. If you do many campaigns, then in at least ninety five out of a hundred, the true number is inside of the range. We tried it with fifty campaigns. Here, it was inside each time.

[sure.9 | normal | Thulin 2013, §1, p. 2; §2.3, p. 6; O'Neill 2021, §1, p. 4]
There's a second recipe, from Wilson. It's usually a bit shorter, and it doesn't need any search. You solve one quadratic equation, and its two solutions are the two ends. What you find in the middle between them is a small surprise. That's derivation D eight.

[sure.10 | question | -]
And there's a third one. You find it in nearly every school book. You take the result, and you go the same distance to both sides. It's simple, and it's a trap. Do you see what goes wrong when all forty flights are good?

[sure.11 | normal | Thulin 2013, §2.3, p. 6]
The range has no width at all. From one hundred to one hundred percent. After forty flights, it says that your drone is perfect, and that it's completely sure. That's nonsense. So don't use this one. The other two always leave a doubt.

[sure.12 | normal | -]
So how do you get a narrower range? With more flights. With our four hundred, it goes from ninety one to ninety six percent. That's ten times the work, and the range is about a quarter as wide.

[sure.13 | key | -]
A pass rate without a range is only half an answer. Say how many flights you did, how many were good, and what you can believe because of it.

## green | When everything is green

[green.1 | normal | -]
Now the special case that everybody likes most. No failure at all. That's how our first campaign ended. And that's where people fool themselves most easily.

[green.2 | question | -]
Our drone isn't perfect. About one in thirteen sinks too deep. How often will a campaign of forty flights not show you a single failure?

[green.3 | normal | -]
Let's compute it. The first flight is good with ninety two percent. The first two are both good with ninety two percent of ninety two percent. And so on, forty times. What's left is about four percent. So four out of a hundred teams would see only green, and be happy.

[green.4 | normal | -]
And if they'd flown only twenty times, it would be twenty out of a hundred. One team in five. So all green doesn't mean that the drone is good. It means that a bad drone would've needed luck. And the more flights you do, the more luck it would've needed.

[green.5 | normal | Hanson & Beard 2010, App. B.2, p. 58; Thulin 2013, §2.1, p. 4]
That gives us a rule. You choose two numbers. R is the pass rate that you want to show. And C is how sure you want to be. A drone that's just at R gets through all flights with R, times R, times R, once for each flight. When this chance is smaller than one minus C, you can stop. Then luck isn't a good excuse any more.

[green.6 | normal | -]
An example. You want to show that ninety nine out of a hundred drones are good. And you want to be ninety percent sure. How many flights do you need, if not a single one fails? Take a guess, before I tell you.

[green.7 | normal | -]
It's two hundred and thirty. And all of them must be good. You see how R to the power of n falls, and there, it crosses the line. How to get this number without a computer, that's derivation D seven.

[green.8 | normal | -]
And if there's one failure? Then it isn't over. But you need more flights to balance it. With one failure, you need three hundred and eighty eight flights for the same promise.

[green.9 | normal | Hanson & Beard 2010, §4.1, p. 24, Table 2]
For a rocket, people want more than that. NASA's guide has a table. If only twenty seven out of ten thousand may fail, you need eight hundred and fifty two flights without a failure. With one failure, it's one thousand four hundred and forty. And it's quite normal to run two thousand of them.

[green.10 | question | -]
And here's a clever plan. You start with two hundred and thirty flights. There's a failure. So you simply go on, until the numbers are good enough. Then you stop, quickly. What's wrong with that?

[green.11 | normal | Hanson & Beard 2010, §4.1, p. 25]
You've given yourself many chances, and you've stopped at the lucky one. It's like throwing a coin, until heads is in front. The guide says it clearly, that's not acceptable. So you decide how many flights you'll do before the first one. And then you stick to it.

[green.12 | normal | -]
And the hundred good flights from the last lecture? What can you promise after that, if you want to be ninety five percent sure? Now you can work that out yourself. It's one of the questions at the end of the lesson. You won't like the answer.

[green.13 | key | -]
All green isn't a proof. It tells you how much luck a bad drone would have needed. So plan the number of flights first, and count each failure.

## sky | From the desk to the sky

[sky.1 | normal | -]
Up to now, all of that happened on one computer. That's called software in the loop. The pilot is real, and everything else is made of numbers. It's cheap, it's fast, and nobody gets hurt. But the drone doesn't fly on your desk. So we go to the real world, step by step.

[sky.2 | normal | Gundy-Burlet 2013, §V, pp. 4, 5]
The first step is processor in the loop. The code moves to a chip like the one in the vehicle. For Ladee, that was a cheap one, similar to the real one. And here, you see things that you couldn't see before. Is it fast enough? Do the parts talk to each other? What does a delay do to the controller?

[sky.3 | normal | Gundy-Burlet 2013, §V, p. 5]
The second step is hardware in the loop. Now it's real flight electronics, with its real wires. A computer next to it plays the world. It sends the sensor data, and it gets back the commands for the motors. The flight computer believes that it's flying. It never leaves the table.

[sky.4 | question | -]
So now the computer is real, and so are the wires. What's still not real?

[sky.5 | normal | -]
The air. The motors, the propellers, and the sensors with their bad moods. All of them are still your model. If your model has forgotten something, then this test forgets it, too. That's why the last step is always a flight. A small one, tied down, and with somebody at the switch.

[sky.6 | normal | Gundy-Burlet 2013, §V, p. 5]
There's one more trick from Ladee, and I like it a lot. They put a flight computer into a box that they could carry, and travelled with it. They visited everybody who built a part for the probe, and plugged it in, long before the real assembly. Where they'd done that, they found the mistakes early. Where they hadn't, they found critical ones late.

[sky.7 | normal | -]
How do you compare these steps? You fly the same flights, with the same limits, at each step. On the desk, on the chip, on the table, and then in the air. If a flight is good here, and bad there, then you know where to look. It has to be something that's new in this step.

[sky.8 | normal | Ariane 501 report, §2.3; §4, R2]
You remember the rocket. Its box had been tested alone, but never as a part of the simulated flight. After the accident, the first lessons were simple. Test the whole system, with as much of the real hardware as possible, and with the real path.

[sky.9 | normal | NASA SE Handbook, §5.3, p. 108]
There's an old saying for that, and NASA's handbook quotes it. Test as you fly, and fly as you test.

[sky.10 | normal | -]
And at the end, you write it down. Which version of the code, which dice, which limits. Each failure, and what you've learned from it. And also, in plain words, what you haven't shown. A good report has a place for that. It's the most honest part of the whole work.

[sky.11 | key | -]
Each step makes one more thing real, and the last one is the flight. Use the same flights and the same limits at each step, and say what you haven't shown.

## recap | What stays

[recap.1 | normal | -]
Let's look back. Verification asks if you followed the list. Validation asks if it works in the world. The box in the rocket had passed its list. The list didn't know the rocket.

[recap.2 | normal | -]
A requirement has a number, a limit and a condition. Each one needs a test, and each test needs a requirement.

[recap.3 | normal | -]
Then you throw dice, for drones that are a little different each time. You look at each failure. And you keep the dice honest.

[recap.4 | normal | -]
A pass rate needs a range. And all green isn't a proof, so you choose the number of flights before you start.

[recap.5 | normal | -]
Now it's your turn. You write the two recipes for the range, the dice, and the table without gaps. There are the derivations D seven and D eight. And then comes the project of this module. There, you put it all together, for your own drone.

[recap.6 | normal | -]
This was the last lecture of the course. Think back for a moment to the first one. There was one star, and there were two lists of three numbers that didn't agree. From there, you've come a long way. You can say how something is turned, how it moves around the Earth, and how to find out where it is, when all the sensors lie a little. You can turn it, and land it, and make it fly.

[recap.7 | normal | -]
And now you can also say how sure you are. I think that's the best thing that an engineer can learn. Not, it works. But, here's what I've shown, here's how, and here's what I don't know yet. Go and fly something. And write down what you expect, before you start.
