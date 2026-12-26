# m01.L1 Frames and direction cosine matrices

## open | Frames and direction cosine matrices

[open.1 | normal | M&C §4.2.1, p. 125]
Imagine you are on a spacecraft team, and it is your first week. The spacecraft carries a star tracker, which is basically a digital camera that looks at the stars. It has just found a bright star, and it reports the direction to that star as three numbers.

[open.2 | normal | M&C Ch. 5, p. 184]
Now you look the same star up in the star catalog. The catalog also gives you a direction, also as three numbers. But they are three different numbers. It is the same star, at the same moment, and nobody made a mistake.

[open.3 | normal | M&C Ch. 5, p. 184]
So why do they disagree? Because the camera is bolted to the spacecraft, and it measures along the spacecraft's own axes. The catalog uses axes that are fixed among the stars. If you can work out what connects the two sets of numbers, you know how the spacecraft is oriented in space. That orientation is called the attitude.

[open.4 | normal | M&C §2.8, p. 40]
And what connects them is a single matrix with nine numbers in it. Finding that matrix is what the whole field of attitude determination is about. In this lecture we build it from nothing, one step at a time, until you could write it down yourself.

[open.5 | normal | M&C Ch. 1, pp. 1, 3 and 6]
Why does anybody care that much about orientation? Think of the Hubble Space Telescope. To take a picture of something very faint, it has to stare at one spot in the sky for hours. And while it stares, it stays on target to within seven thousandths of an arcsecond. That is the width of a human hair, seen from about one and a half kilometres away.

[open.6 | normal | -]
You can't hold a direction that well unless you can describe it exactly. So before sensors, before filters and before controllers, we need a clean way to write down which way something points. That is the job of this first module, and it starts here.

[open.7 | normal | -]
Let me show you where this sits in the course. This is lesson one of Module one. Next come Euler angles and quaternions, which are two shorter ways to write the same information. In Module six you will build a filter that estimates the attitude from noisy sensors. All of it rests on the matrix we build today.

[open.8 | normal | -]
You need three things from school or university. You should know what a vector is, how to take a dot product, and how to multiply a matrix by a vector. If the dot product is a bit rusty, don't worry. We will go through it again when we need it.

[open.9 | key | -]
By the end, you will be able to do four things. Explain what the attitude matrix does to a set of numbers. Read directly from the matrix where each body axis points. Build the matrix for a simple turn, and combine several turns in the right order. And describe any attitude as one single turn about one axis.

## frames | 1 · What is a reference frame?

[frames.1 | normal | -]
Let's start with a word we have already used without explaining it. As you heard, the camera measures along the spacecraft's own axes. A set of axes like that is called a reference frame.

[frames.2 | normal | M&C §2.4, p. 24]
In three dimensions, a frame is three arrows. Each arrow has length one, and each is perpendicular to the other two. That is all it is. Picture the corner of a room, where two walls meet the floor. The three edges that run out of that corner make a frame.

[frames.3 | normal | M&C §2.5, pp. 30–31]
There is one more rule, and it is about the order of the arrows. Point the fingers of your right hand along the first axis, and curl them towards the second. Your thumb now points along the third axis. A frame that passes this test is called right-handed, and every frame in this course is right-handed.

[frames.4 | normal | M&C §2.6, p. 31]
Strictly speaking, a frame also has an origin, the point where the three arrows start. For orbits that matters a lot. For attitude, what matters is which way the axes point. So today you can slide a frame around as much as you like, and nothing changes.

[frames.5 | normal | M&C §2.6.1, p. 31]
We need two frames. The first one is the body frame, and we call it B. Its three axes are b one, b two and b three, and they are attached to the spacecraft. When the spacecraft turns, they turn with it. In practice, engineers often tie this frame to a stiff structure that holds the most important sensors and instruments, so that everybody measures from the same axes.

[frames.6 | normal | M&C §2.6.2, p. 32]
The second one is the reference frame, and we call it N. Its axes are n one, n two and n three. In this lecture, N is fixed among the stars. You may wonder how anybody can attach axes to the sky. The standard frame is tied to the positions of several hundred radio sources, all of them far outside our galaxy.

[frames.7 | plain | -]
So keep this picture in your head. N is grey, and it never moves. B is in colour, red, green and blue, and it rotates with the spacecraft. The attitude is simply the answer to one question. How is the coloured frame turned, compared with the grey one?

## arrow | 2 · One arrow, two sets of numbers

[arrow.1 | normal | M&C §2.4, p. 25]
Now we put something into the picture. This yellow arrow points from your spacecraft towards the Sun. Please notice that I have not given you any numbers yet. The arrow is a real thing in space. It has a length and a direction, and it does not care which axes you choose.

[arrow.2 | normal | -]
The numbers only appear when you choose a frame. So let's choose N, and ask a very concrete question. How far does the arrow reach along n one?

[arrow.3 | normal | M&C §2.4, p. 25, Eq. (2.41)]
Here is a good way to picture it. Shine a light so that the arrow drops a shadow straight onto the first axis. The length of that shadow is the first component. Do the same for the second axis and for the third. For our arrow, the shadows are zero point six, zero point eight and zero point nine. We write them in a column and call it r in N.

[arrow.4 | normal | M&C §2.4, pp. 25–26]
In mathematics, that shadow is a dot product. If you take the dot product of the arrow with an axis of length one, you get the length of the arrow, times the cosine of the angle between them. And that is exactly how long the shadow is. So whenever you see a dot product with an axis today, think of a shadow.

[arrow.5 | normal | M&C §2.4, p. 26]
Now the spacecraft turns. It starts lined up with N, and it rotates by thirty degrees about the vertical axis. Watch the yellow arrow while this happens. The Sun has not moved, so the arrow stays exactly where it is.

[arrow.6 | question | -]
Before I show you the numbers, think about it for a moment. The arrow did not move. So have its three shadows on the body axes changed?

[arrow.7 | normal | -]
They have, because the axes underneath the arrow have turned. The first shadow has grown from zero point six to zero point nine two. The second has shrunk from zero point eight to zero point three nine. The third is still zero point nine, because the vertical axis is the one we turned about, so it stayed in place.

[arrow.8 | normal | M&C §2.4, pp. 27–28, Eq. (2.50)]
Here is a nice way to check that nothing strange has happened. Square the three numbers in N and add them up. You get one point eight one. Now do the same in B. You get one point eight one again. The length of the arrow is the same in both frames, as it has to be, because it is the same arrow.

[arrow.9 | normal | M&C §2.4, p. 26]
This way of looking at a rotation has a name. It is called the passive view. The vector stays where it is, and we describe it in a new frame. There is also an active view, where the frame stays put and the vector itself turns. Both are correct, but they give opposite signs, and mixing them up is a classic source of errors. We will see a real case later. This course always uses the passive view.

[arrow.10 | key | -]
So remember this first result. One arrow can have many sets of numbers, one for each frame. When a spacecraft turns, the Sun and the stars stay where they are, and only their numbers in the body frame change.

## build | 3 · Building the attitude matrix

[build.1 | normal | -]
We found the new numbers by looking at shadows on a picture. That works for one arrow. But a star tracker sees many stars, and you don't want to draw a picture for each of them. We want a recipe that turns the N numbers of any arrow into its B numbers. So let's find that recipe.

[build.2 | normal | -]
Begin with the first body axis, b one. The spacecraft turned by thirty degrees, so b one now lies between n one and n two. What are its shadows? Along n one it reaches cosine thirty degrees, which is zero point eight seven. Along n two it reaches sine thirty degrees, which is one half. It has not tilted up or down, so its shadow on n three is zero.

[build.3 | normal | M&C §2.4, p. 24, Eq. (2.38b)]
We want the first number in B, which is the shadow of our arrow r on b one. That is the dot product of the two, and now we know both of them in N components. So multiply them entry by entry, and add. Zero point eight seven times zero point six is zero point five two. One half times zero point eight is zero point four. Zero times zero point nine is nothing. Together that makes zero point nine two.

[build.4 | normal | -]
And there it is. Zero point nine two is the number we got from the picture a minute ago. But this time we didn't need the picture. We only needed to know how b one lies in the frame N.

[build.5 | normal | -]
Now do the same with b two. It has turned away from n two, back over n one, so its first shadow is negative. Its shadows are minus one half, zero point eight seven and zero. The dot product with our arrow gives zero point three nine. And b three is still the vertical axis, so its shadows are zero, zero, one, and it simply returns zero point nine.

[build.6 | normal | M&C §2.4, pp. 24–25, Eqs. (2.42)–(2.43)]
Look at what we have just done. We did three dot products, always with the same arrow, but each time with a different body axis. That is exactly what happens when you multiply a matrix by a vector. So stack the three body axes on top of each other, as three rows, and all three calculations become one single matrix product.

[build.7 | normal | M&C §2.8, p. 40, Eq. (2.99)]
This is the attitude matrix, and we call it A B N. The rule is short. r in B equals A B N times r in N. You read the two small letters from right to left. The matrix takes numbers that belong to N, and gives you numbers that belong to B.

[build.8 | normal | M&C §2.4, pp. 25–26, Eq. (2.43)]
It has a second name, the direction cosine matrix, or DCM for short. Now you can see where the name comes from. Every entry is the dot product of one body axis with one reference axis. Both have length one, so what is left is the cosine of the angle between them. The matrix is nothing more than a table of nine cosines.

[build.9 | question | -]
Here is a question to check the idea. Suppose the spacecraft has not turned at all, so B and N are lined up. What does the matrix look like then?

[build.10 | normal | -]
Each body axis lies on its own reference axis, so the cosine there is one. It is perpendicular to the other two, so those cosines are zero. You get ones on the diagonal and zeros everywhere else, which is the identity matrix. And that makes sense, because if nothing has turned, the numbers should not change.

[build.11 | key | -]
The attitude matrix translates numbers. You give it a vector in N components, and it returns the same vector in B components. It does this with three dot products, one for each body axis.

## read | 4 · Reading the matrix like a map

[read.1 | normal | -]
In real work you often don't build this matrix yourself. Somebody sends it to you, or it comes out of a simulation, and you need to understand what it is telling you. The good news is that you can read it directly, without any calculation.

[read.2 | normal | M&C §2.4, pp. 26–27, Eq. (2.45)]
Remember how we built it. We stacked the body axes as rows. So row one is b one, row two is b two and row three is b three, each written in N components. If you want to know where a body axis points in space, you just read its row.

[read.3 | normal | -]
Let's use that. Say your telescope looks out along b one, and I hand you this matrix. Where does the telescope point? Read row one. Zero point eight seven, one half, zero. So it points mostly along n one, partly along n two, and not up or down at all. That is the thirty degree turn, and you can see it straight away.

[read.4 | normal | M&C §2.4, pp. 26–27, Eq. (2.45)]
The columns tell the story from the other side. Column one collects the shadows of n one on the three body axes. So the columns are the reference axes, as the spacecraft sees them. If a passenger on board asked you where n one is, you would read out column one.

[read.5 | question | -]
Now try it yourself. The solar panels on this spacecraft face along b two. Which part of the matrix tells you where they point in space, and what does it say?

[read.6 | normal | -]
Row two is b two, so that is the row you need. It reads minus one half, zero point eight seven, zero. So the panels face mostly along n two, and partly backwards along n one. If you know where the Sun is in N, you can now tell whether they get any light.

[read.7 | key | -]
The rows of A B N are the body axes, written in N. The columns are the reference axes, written in B. If you remember only one thing about this matrix, remember the rows.

## legal | 5 · Which matrices are real attitudes?

[legal.1 | normal | -]
There are nine numbers in the matrix, but you can't choose them freely. The rows have to be the axes of a frame, and we said at the beginning that frames follow strict rules. This is useful, because it gives us a way to test a matrix. If a number was corrupted, or somebody made a typing mistake, the test will often show it.

[legal.2 | normal | M&C §2.4, p. 27]
The first rule was that every axis has length one. So take row one, square its entries and add them. Zero point seven five plus zero point two five gives one. The second rule was that the axes are perpendicular, so the dot product of two different rows must be zero. Row one with row two gives minus zero point four three plus zero point four three, and that is zero. Our matrix passes.

[legal.3 | normal | M&C §2.4, p. 27, Eq. (2.48)]
You can write all of these checks in one line. The matrix times its own transpose must be the identity. When you multiply it out, the ones on the diagonal say that each axis has length one, and the zeros next to them say that the axes are perpendicular.

[legal.4 | normal | M&C §2.4, pp. 26–27, Eqs. (2.44) and (2.48)]
This line also gives us a present. Suppose you want to go the other way, from B numbers back to N numbers. Normally you would have to invert the matrix, and that is work. But if the matrix times its transpose is the identity, then the transpose already is the inverse. So to go back, you just swap rows and columns. A N B is the transpose of A B N.

[legal.5 | normal | M&C §2.9.1, p. 42]
We can also count how much freedom is left. There are nine numbers. Three conditions say that the lengths are one, and three more say that the axes are perpendicular. That is six conditions, and nine minus six is three. So an attitude really has only three degrees of freedom. That is why, in the next lesson, we can try to describe it with just three angles.

[legal.6 | normal | -]
There is one more trap. Take our body frame and flip the blue axis, so that it points down instead of up. All lengths are still one, and all angles are still ninety degrees. So the matrix still passes the test we just made.

[legal.7 | question | -]
But could you ever turn a real spacecraft so that it ends up like this?

[legal.8 | normal | M&C §2.5, p. 31, and §2.4, p. 28]
You could not. Try the right-hand rule on it, and your thumb points the wrong way. The frame has become left-handed, like the reflection of a spacecraft in a mirror. No rotation can do that. The number that reveals it is the determinant. For any matrix that passes the first test, it is either plus one or minus one. Plus one is a real rotation. Minus one is a mirror image.

[legal.9 | key | -]
So there are two tests for a real attitude matrix. Its transpose must be its inverse, and its determinant must be plus one.

## turn | 6 · Building rotations yourself

[turn.1 | normal | -]
So far we have used one example, a turn of thirty degrees about the vertical axis. Now we make it general. We want the matrix for a rotation by any angle a, about each of the three axes. These three matrices are the building blocks for almost everything that follows, and you never have to memorise them. You can rebuild them in a minute from a small sketch.

[turn.2 | normal | M&C §2.9.1, p. 42]
We look straight down on the third axis, so it points out of the screen towards you. The frame turns by the angle a, counterclockwise. That is the positive direction. And we already have the plan. Find the shadows of each body axis, and write them as rows.

[turn.3 | normal | M&C §2.4, p. 25, Eq. (2.43b)]
Take b one first. It has length one, and it makes the angle a with n one. So its shadow along n one is cosine a, and its shadow along n two is sine a. It stays flat in the picture, so the last entry is zero. Row one is cosine a, sine a, zero.

[turn.4 | normal | M&C §2.4, p. 25, Eq. (2.43b)]
Now b two. It is always ninety degrees ahead of b one, so when b one moves up, b two leans to the left, over the negative side of n one. That gives a first shadow of minus sine a. Its second shadow is cosine a. And b three did not move, so row three is zero, zero, one. That is the complete matrix, and we call it R three of a.

[turn.5 | normal | M&C §2.9.6, p. 55, Eq. (2.164)]
The other two follow in the same way. For a rotation about the first axis, the first row and the first column belong to the axis that stays fixed. For a turn about the second axis, it is the second row and the second column. In all three you find two cosines, one sine with a plus and one sine with a minus.

[turn.6 | normal | M&C §2.9.6, p. 55, Eq. (2.164)]
The only thing people get wrong is where the minus sign goes. For axes one and three, the minus is below the diagonal. For axis two, it is above. That looks like an exception, but it isn't. The axes follow each other in a circle, one, two, three and back to one. The plus sine always sits where an axis meets the next one in the circle. That is one two, two three, and three one.

[turn.7 | normal | -]
When you are not sure about a sign, don't trust your memory. Test it with a case you can see. Take a turn of ninety degrees about axis three. Then b one must land exactly on n two, so row one must be zero, one, zero. Put ninety degrees into our matrix. The cosine is zero and the sine is one. Row one is zero, one, zero. It works.

[turn.8 | normal | M&C §2.4, p. 26, with footnote 1]
Now to the real case I promised you. If you use the active view, where the vector turns and not the frame, the plus and the minus sine change places. Both versions are in use. And overlooking the difference has caused real errors in flight software. On the WMAP spacecraft, for example, a correction to the star tracker measurements had the wrong sign. Luckily it was easy to fix. So whenever you take a rotation matrix from a book or a library, do the ninety degree test first.

[turn.9 | key | -]
To build any simple rotation, draw the axes, find the shadows and write them as rows. Then check the result with ninety degrees.

## chain | 7 · Combining turns

[chain.1 | normal | -]
Often one turn isn't enough. Think back to the star tracker from the beginning. I made that story a little too simple, because I told you that the camera measures along the spacecraft's axes. In reality it has its own axes, and it is mounted on the spacecraft at some angle. So now there are three frames, the stars, the body and the tracker. To get from one end to the other, we need to know how to combine matrices.

[chain.2 | normal | M&C §2.4, p. 27, Eqs. (2.46)–(2.47)]
Let's call three frames F, G and H. You start with numbers in F. The first matrix, A G F, turns them into numbers in G. The second matrix, A H G, takes those and turns them into numbers in H. So you multiply by one matrix, and then you multiply the result by the other one. That means the two matrices together make a single matrix, which goes directly from F to H.

[chain.3 | normal | M&C §2.4, p. 27, Eq. (2.47)]
Look at the order. The first turn stands on the right, because it is next to the vector and acts on it first. Every new turn is added on the left. The small letters help you to check it. The two letters that touch each other must be the same, here G and G. If they don't match, something is in the wrong place.

[chain.4 | normal | -]
The order isn't just a matter of notation. It changes the result, and you can try that right now. Take a book and lay it flat on the table, with the cover facing up and the spine on your left. Axis one points to the right, axis two points away from you, and axis three points up.

[chain.5 | normal | -]
First turn the book by ninety degrees about axis one, so that the cover comes up and looks at you. Then turn it by ninety degrees about its own axis three, which now comes out of the cover towards you. Turn it counterclockwise. The book ends up standing on its spine, with the cover still facing you.

[chain.6 | normal | -]
Now lay it back down, and do the same two turns in the opposite order. First ninety degrees counterclockwise on the table, about axis three. Then ninety degrees about its own axis one, which now points away from you. This time the book stands upright with its spine towards you, just as it would on a shelf.

[chain.7 | normal | -]
You did the same two turns, and you got two different attitudes. The matrices say the same thing. If you multiply R three by R one, you get a different matrix than if you multiply R one by R three. With ordinary numbers, the order of a product doesn't matter. With rotations it does.

[chain.8 | question | -]
Let's go back to the letters for a moment. You have the chain from F to G to H, and now a fourth frame K comes after H. Where do you put the new matrix?

[chain.9 | normal | M&C §2.4, p. 27, Eq. (2.47)]
It goes on the far left. A K H, times A H G, times A G F. Check the letters that touch. H meets H, and G meets G. What remains on the outside is K and F, and that is exactly the matrix you wanted, the one from F to K.

[chain.10 | key | -]
Turns are combined by multiplying their matrices. The first turn stands on the right, each new one goes on the left, and the order matters.

## euler | 8 · Every attitude is one single turn

[euler.1 | normal | -]
Let's stay with the book for one more minute. In the first experiment it needed two turns, one about axis one and one about axis three. Now lay it flat again, and imagine you want to reach the same final position in one smooth motion, without stopping in between.

[euler.2 | question | -]
Is there one single axis that you could spin the book about, so that it lands in the same place?

[euler.3 | normal | M&C §2.8, p. 40, with footnote 6; Ch. 1, p. 2]
There is. And it isn't a lucky accident of this example. It always works. However complicated the manoeuvre was, you can get from the start to the end with one turn about one fixed axis. This is called Euler's theorem, after Leonhard Euler, who laid the foundations of this subject in the eighteenth century.

[euler.4 | normal | M&C §2.8, pp. 40–41, Eqs. (2.99)–(2.100)]
How do you find that axis? Think of a spinning top. Everything on it moves, except the points on the axis itself. So the axis has the same components before and after the turn. Written as an equation, the matrix times e gives e again. If you know linear algebra, you will recognise it. The axis e is an eigenvector of the matrix, and its eigenvalue is one.

[euler.5 | normal | -]
For our book, the computer gives us the axis one, minus one, one, scaled to length one. The angle is one hundred and twenty degrees. Let's check the axis by hand. The matrix takes the third number, then minus the first, then minus the second. That gives one, minus one, one. It has come back unchanged, so this really is the axis. Now watch the single turn. It lands exactly on the faint frame, where the two turns ended.

[euler.6 | normal | M&C §2.9.1, pp. 41–42, Eqs. (2.105)–(2.106)]
Can we also go the other way, and build the matrix when we know the axis e and the angle? We can, and the idea is quite simple. Take any vector, and split it into two parts. One part lies along the axis. The other part is perpendicular to it.

[euler.7 | normal | M&C §2.9.1, p. 42, Eq. (2.107)]
The part along the axis doesn't change at all, just like the points on the axis of the spinning top. The perpendicular part moves around a circle. After a turn by the angle phi, it is cosine phi times itself, and minus sine phi times the direction at right angles to it. That direction comes from the cross product of e with the vector.

[euler.8 | plain | M&C §2.9.1, p. 42]
Why is there a minus sign? Because we use the passive view. The frame turns forwards, so when you sit in that frame, everything outside seems to turn backwards. It is like sitting on a merry-go-round, where the whole world spins the other way.

[euler.9 | normal | M&C §2.9.1, p. 42, Eq. (2.108)]
If you write those three pieces as matrices, you get this formula. It looks heavy, but you now know what each piece does. The first and the last term keep the part along the axis, and shrink the rest by the cosine. The middle term is the sideways part, with its minus sign. The brackets with the small cross are just the cross product, written as a matrix.

[euler.10 | normal | -]
Let's test it with something we know. Take the third axis for e, and an angle a. The formula then gives cosine a on the first two places of the diagonal, plus sine a above it, minus sine a below it, and a one in the corner. That is R three, exactly the matrix we built from shadows. So the simple rotations are just special cases of this one formula.

[euler.11 | key | -]
Every attitude, however you reached it, is one turn by one angle about one axis. And the axis is the direction that the matrix leaves unchanged.

## back | 9 · Getting the angle back

[back.1 | normal | -]
One question is left, and it comes up as soon as you want to control a spacecraft. You have two attitudes, where the spacecraft is and where it should be. The matrix between them describes the error. Now you want one number that says how big that error is. That number is the angle of the single turn.

[back.2 | normal | M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113)]
There is a neat shortcut. Add up the three numbers on the diagonal of the matrix. This sum is called the trace. Now watch what happens when I move the axis around, but keep the angle fixed. All nine numbers change, and yet the trace stays exactly the same. So the trace depends on the angle, and on nothing else.

[back.3 | normal | M&C §2.9.1, p. 43, Eqs. (2.112)–(2.113)]
That means you can solve for the angle. It comes out as the inverse cosine of a simple function of the trace. I'm not going to show you that function, because you can find it yourself in three lines, from the formula we just looked at. That is derivation D one in the lesson.

[back.4 | normal | -]
On paper, we would be finished. In a computer, there is a trap, and it bites exactly when you need good accuracy. A well controlled spacecraft has a very small error angle. So let's try it. We take an angle of ten to the minus eight radians, build the matrix, and read the angle back with the inverse cosine.

[back.5 | normal | -]
The answer is zero. Not nearly zero, but exactly zero. The error has disappeared, and your software thinks that the pointing is perfect.

[back.6 | normal | -]
What went wrong? Look at the cosine curve near zero. It is almost flat there. If you move a little to the side, the height hardly changes. For ten to the minus eight radians, the cosine differs from one only in the seventeenth decimal place. A normal double precision number can't hold that many digits, so the computer stores a plain one, and the information about the angle is gone.

[back.7 | normal | -]
The sine curve behaves in the opposite way. Near zero it is steep, and a small angle gives a sine of about the same size. So nothing is lost. If we can get the sine from the matrix as well, we are safe.

[back.8 | normal | M&C §2.9.1, p. 43, Eq. (2.114)]
And we can. Go back to the big formula, and look at the entries on opposite sides of the diagonal. If you subtract one from the other, everything cancels except the sine term. So the sine is hidden in the difference between the matrix and its transpose. The same difference also gives you the direction of the axis.

[back.9 | normal | -]
Then you give both numbers, the sine and the cosine, to a function called atan2, which is the arc tangent with two inputs. Here is the comparison, for forty random axes. In red, the inverse cosine gets worse and worse as the angle shrinks, until it returns exactly zero. In green, the arc tangent keeps its full accuracy, all the way down.

[back.10 | normal | M&C §2.9.1, p. 43, Eqs. (2.114)–(2.115)]
There is a second difficult spot, at the other end, near one hundred and eighty degrees. There the sine goes to zero again, so the difference that gave us the axis disappears. You then have to take the axis from a different part of the matrix. The lesson text shows you how, and the grader will test your code on both cases.

[back.11 | key | -]
You can always read the angle back from the matrix. But for small angles, use the sine and the cosine together, and never the inverse cosine alone.

## recap | Recap

[recap.1 | normal | -]
Let's walk back through the whole story. We started with a star that had two sets of numbers. One came from a camera on the spacecraft, and one came from a catalog. We said that whoever can connect them knows the attitude.

[recap.2 | normal | M&C §2.4, pp. 24–27; §2.8, p. 40]
The connection is the attitude matrix. It takes the numbers of a vector in N, and returns the numbers of the same vector in B. Its rows are the body axes, so you can read it like a map. Its transpose takes you back, and its determinant is plus one.

[recap.3 | normal | M&C §2.4, p. 27, Eq. (2.47); §2.8, p. 40]
You can build the simple rotations from shadows, and check them with ninety degrees. You combine turns by multiplying, with the first turn on the right. And in the end, every attitude is one single turn about one axis.

[recap.4 | normal | -]
Now it's your turn. Open the lesson notebook and play with the axis and the angle in the explorer. Watch what the trace does. Then write the functions yourself, and let the grader check them. If you get stuck on a sign, draw the axes, and look at the shadows.

[recap.5 | normal | -]
One thing may bother you already. We use nine numbers for something that has only three degrees of freedom. That seems wasteful. Can't we just use three angles? You can, and many engineers do. It works well, until you reach one particular attitude, and there it breaks down. That is what lesson two is about. See you there.
