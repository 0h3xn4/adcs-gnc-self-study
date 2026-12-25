# m01.L3 Quaternions

## open | Quaternions

[open.1 | normal | M&C Ch. 1, p. 2]
Late in nineteen seventy nine, a satellite called Magsat was launched. The team behind it had a practical problem. They had to work out the attitude of the satellite again and again, from many measurements, and they had to do it fast.

[open.2 | normal | M&C Ch. 1, p. 2]
A good method was already known. But it needed so much computing that it was not practical for most missions, not even on the mainframe computers of that time. So Malcolm Shuster developed a faster one for Magsat. It was the first method of its kind that was suited to computers on board a spacecraft. And according to our main book, it is still the most widely used one.

[open.3 | normal | M&C Ch. 1, p. 2]
The method is called Quest, and that is short for quaternion estimator. So at the heart of it there is no matrix, and there are no yaw, pitch and roll. There is a quaternion. That is a set of four numbers, and today you will learn what these four numbers mean.

[open.4 | normal | -]
Quaternions have a bad reputation. Many people learn the rules, use a library, and never quite know what they are doing. I think that is a pity, because you already have the most important idea. You met it at the end of lesson one, and we only have to pick it up again.

[open.5 | normal | M&C §2.8, p. 40; §2.9.2, p. 45]
Let me remind you where we are in Module one. In lesson one we built the attitude matrix, and we found that every attitude is one single turn, by one angle, about one axis. In lesson two we tried to describe an attitude with three angles. That was easy to picture, but at one pitch angle it broke down. And we heard that no set of three numbers can avoid such a bad point.

[open.6 | normal | -]
So three numbers are not enough, and nine are far more than we need. Today we take four. And in lesson four, we will let the spacecraft move, and see how these four numbers change with time.

[open.7 | key | -]
By the end, you will be able to do four things. Write down the quaternion of a turn, and say what each number means. Get from a quaternion to the matrix and back. Combine two turns, without falling into the most common trap. And compute how far a spacecraft is away from where it should point.

## half | 1 · One turn, four numbers

[half.1 | normal | -]
Let's go back to the book from lesson one. We turned it by ninety degrees about axis one, and then by ninety degrees about axis three. And we found that a single turn does the same job. The axis was one, minus one, one, scaled to length one. The angle was one hundred and twenty degrees.

[half.2 | normal | -]
If you want to store that turn in a computer, what do you need? You need the axis, which is three numbers, and you need the angle, which is one more. So four numbers would be quite natural. You could just write them down as they are.

[half.3 | normal | M&C §2.9.3, p. 45, Eq. (2.124)]
The quaternion does almost that, but it packs them a little differently. Take half of the angle. The first three numbers are the axis, multiplied by the sine of that half angle. The fourth number is the cosine of the half angle. That is all. Axis times sine, and then the cosine.

[half.4 | normal | -]
Let's do it for the book. The angle is one hundred and twenty degrees, so half of it is sixty degrees. The sine of sixty degrees is zero point eight seven. Each entry of the axis has the size zero point five eight, and if you multiply the two you get one half. The cosine of sixty degrees is also one half.

[half.5 | normal | -]
So the quaternion of our book is one half, minus one half, one half, one half. It could hardly be nicer. Two turns of ninety degrees, and the whole result fits into four numbers that you can remember.

[half.6 | normal | M&C §2.7, p. 37, Eq. (2.81)]
The parts have names. The first three numbers together are called the vector part, because they form an arrow. That arrow lies along the axis of the turn. The fourth number is called the scalar part, and we write it as q four.

[half.7 | question | -]
You may be wondering about one thing. Why on earth do we take half of the angle, and not the whole one?

[half.8 | normal | M&C §2.9.3, p. 46]
Here is the short answer. When you use a quaternion, you always multiply two of its numbers with each other. You will see that in a few minutes. So every entry of the matrix is built from two halves, and two halves of the angle together make the whole angle. If we had used the whole angle from the start, we would end up with twice the turn.

[half.9 | key | -]
A quaternion is one turn about one axis, written with half of the angle. The first three numbers are the axis times the sine, and the last one is the cosine.

## read | 2 · How to read a quaternion

[read.1 | normal | -]
Now let's get a feeling for these numbers. We take a very simple turn, about the vertical axis, and we start with an angle of zero.

[read.2 | normal | M&C §2.7, p. 39, Eq. (2.90)]
At zero degrees, the sine is zero and the cosine is one. So the quaternion is zero, zero, zero, one. This one has its own name, the identity quaternion. It means that nothing has turned. Whenever you see it, body and reference are lined up.

[read.3 | normal | -]
Now we turn to ninety degrees. Half of that is forty five degrees, where sine and cosine are both zero point seven one. So we get zero, zero, zero point seven one, zero point seven one. The vector part points along the vertical axis, because that is what we turn about.

[read.4 | normal | -]
We go on to one hundred and eighty degrees. Half of it is ninety degrees. Now the sine is one and the cosine is zero. The quaternion is zero, zero, one, zero. The scalar part has disappeared, and everything is in the vector part. Please remember this case. It will cause trouble later.

[read.5 | normal | -]
So you can read the two parts almost like two pointers. As the turn grows from zero to half a turn, the vector part grows from zero to one, and the scalar part shrinks from one to zero. A quaternion with a last number close to one is always a small turn.

[read.6 | normal | M&C §2.9.3, pp. 45–46]
There is a simple picture for this. Draw a circle with radius one. Put the scalar part to the right, and the length of the vector part upwards. Then the quaternion is a point on this circle, and it sits at half of the turning angle. The spacecraft turns by ninety degrees, and the point moves by forty five.

[read.7 | normal | M&C §2.9.3, p. 46]
And because the point is on a circle with radius one, there is a rule that every attitude quaternion obeys. Square the four numbers and add them up, and you always get one. For the book, that is four times one quarter. We call this a unit quaternion.

[read.8 | normal | M&C §2.9.3, p. 46; §2.9.1, p. 42]
So we have four numbers and one condition. Four minus one is three, and that fits, because an attitude has three degrees of freedom. The matrix had nine numbers and six conditions. If rounding errors creep in, it is much easier to repair one condition than six. You divide the four numbers by their length, and you are done.

[read.9 | question | -]
Here is a small test. Somebody sends you the quaternion zero, zero point one seven, zero, zero point nine eight. Without a calculator, what can you say about this turn?

[read.10 | normal | -]
Only the second number of the vector part is not zero, so it is a turn about axis two. For a spacecraft, that is pitch. The last number is close to one, so the turn is small. If you do want the angle, the cosine of ten degrees is zero point nine eight. So half of the angle is ten degrees, and the turn is twenty.

[read.11 | key | -]
The vector part shows you the axis, and the scalar part shows you how big the turn is. The four squares always add up to one.

## matrix | 3 · From the quaternion to the matrix

[matrix.1 | normal | -]
A quaternion is compact, but in the end we want to do something with it. We want to take the numbers of a star in N, and get its numbers in B. For that we need the attitude matrix. So let's build it from the quaternion.

[matrix.2 | normal | M&C §2.9.1, p. 42, Eq. (2.108)]
We start from something you know. In lesson one, we built the matrix from the axis and the angle. It had three pieces. The cosine times the identity. Minus the sine times the cross product matrix of the axis. And one minus the cosine, times the axis with itself.

[matrix.3 | normal | -]
In this formula we have the whole angle, but our quaternion knows only the half angle. So we need the rules from school that connect the two. The sine of an angle is two times the sine of the half, times the cosine of the half. And the cosine of an angle is the square of the cosine of the half, minus the square of the sine of the half.

[matrix.4 | normal | M&C §2.9.3, p. 45, Eq. (2.125)]
Let's replace the pieces one by one. The cosine in front of the identity becomes q four squared, minus the length of the vector part squared. In the second piece, the sine and the axis melt together, and we get two times q four, times the cross product matrix of the vector part. In the last piece, one minus the cosine is two times the square of the sine. So it becomes two times the vector part with itself.

[matrix.5 | normal | M&C §2.9.3, p. 46]
Look at what has happened. All the sines and cosines are gone. What is left are products of two of our four numbers, and sums of them. That is what I meant when I said that you always multiply two halves. And for a computer this is good news, because products and sums are the cheapest things it can do.

[matrix.6 | normal | -]
Let's test it with the book. q four is one half, so its square is one quarter. The vector part has the squared length three quarters. The difference is minus one half, and that goes on the diagonal. The last piece adds two times one quarter to every diagonal entry, which is plus one half. So the diagonal becomes zero, zero, zero.

[matrix.7 | normal | -]
Beside the diagonal, the second and the third piece either cancel each other, or add up to plus or minus one. And there it is, a matrix with one single entry in every row. Row one says that b one lies on n three. It is exactly the matrix we found in lesson one, when we multiplied the two turns of the book.

[matrix.8 | normal | -]
I have shown you the three pieces, but not what every single entry looks like. That is derivation D four in the lesson. Take a pencil, multiply it out once, and you will never be afraid of this formula again.

[matrix.9 | key | -]
The matrix comes from products of two quaternion numbers. There is no sine in it, no cosine, and no angle at which it breaks down.

## double | 4 · Two quaternions for one attitude

[double.1 | normal | -]
Now we come to a strange property. It confuses almost everybody at first, and it causes real errors. So let's look at it slowly. We take our simple turn about the vertical axis again, and this time we don't stop at half a turn.

[double.2 | normal | M&C §2.9.3, p. 47]
Watch both pictures. On the left the spacecraft turns, and on the right our point moves along its circle, half as fast. After three hundred and sixty degrees, the spacecraft has made one full turn. It is back exactly where it started. But the point has only made half of its way. It sits on the opposite side of the circle.

[double.3 | normal | -]
What are the numbers there? Half of three hundred and sixty degrees is one hundred and eighty. The sine is zero, and the cosine is minus one. So the quaternion is zero, zero, zero, minus one. The attitude is the same as at the start, but the quaternion has the opposite sign.

[double.4 | normal | M&C §2.9.3, p. 47]
Only after a second full turn, at seven hundred and twenty degrees, does the point come home. You can think of the hour hand of a clock. It goes around twice before the day is over. When it points to three, you can't tell from the hand alone whether it is night or afternoon.

[double.5 | question | -]
So a quaternion and its negative belong to the same attitude. Is that only true for full turns, or is it always true?

[double.6 | normal | M&C §2.9.3, p. 47]
It is always true, and you can see it in the formula. Every entry of the matrix is made of products of two quaternion numbers. If you change the sign of all four, then minus times minus gives plus, in every product. Not a single entry of the matrix changes.

[double.7 | normal | -]
You can also see it in the turn itself. Turning by one hundred and twenty degrees about an axis is the same as turning by two hundred and forty degrees the other way round. For the book, the first way gives one half, minus one half, one half, one half. The second way gives the same numbers with the opposite signs. Two ways to turn, one result.

[double.8 | normal | M&C §2.9.3, pp. 47–48]
Could we forbid one of them? You could say that q four must never be negative. Then every attitude has only one quaternion. But when a spacecraft turns smoothly past one hundred and eighty degrees, the quaternion would suddenly jump to the other side of the circle. We are back at three free numbers, and with them comes the kind of trouble that all sets of three numbers have. So it is better to live with the two signs, and to know about them.

[double.9 | key | -]
Every attitude has two quaternions, q and minus q. They describe the same attitude. So never compare two quaternions number by number, unless you have checked the sign first.

## back | 5 · From the matrix to the quaternion

[back.1 | normal | -]
Often you have to go the other way. Somebody gives you a matrix, perhaps from a drawing or from another program, and your software works with quaternions. So how do you get the four numbers out?

[back.2 | normal | M&C §2.9.3, p. 48, Eq. (2.135)]
The trace helps us again, the sum of the diagonal. We know from lesson one that it depends only on the angle. So it also tells you the size of q four. And each diagonal entry, together with the trace, tells you the size of one more number. That way you get the squares of all four. The entries beside the diagonal then give you the signs.

[back.3 | normal | -]
In many programs you will find a shortcut. First compute q four from the trace. Then divide the differences of opposite entries by q four, and you have the other three. It is short, it is fast, and for most attitudes it works perfectly.

[back.4 | question | -]
But think of the special case that I asked you to remember. For which turns does this shortcut fail?

[back.5 | normal | -]
It fails at one hundred and eighty degrees, because there q four is zero, and you would divide by zero. And as so often, the trouble begins before you reach that point. If q four is very small, then a small error in it becomes a large error in the other three.

[back.6 | normal | -]
Let me show you with numbers. We take a turn of one hundred and seventy nine point nine degrees, about the axis of our book. We write down the matrix with six digits after the point, as you might find it in a report. Then we go back to the quaternion. The shortcut gives us a vector part with the length zero point eight seven, where it should be one. That is an error of thirteen percent, from a matrix that looked perfectly fine.

[back.7 | normal | M&C §2.9.3, p. 48]
The cure is simple. Among the four numbers, at least one is always big. Their squares add up to one, so the largest square is at least one quarter. So you compute all four squares first, look for the largest, and divide by that number, not always by q four. For our example, the error then drops below one part in a million.

[back.8 | normal | M&C §2.9.3, p. 48]
And which of the two signs do you get, q or minus q? The matrix can't tell you, because both belong to it. You are free to choose, and many people take the one with a positive q four. But if you follow a moving spacecraft, take the one that is closer to the last quaternion. Then your numbers never jump.

[back.9 | key | -]
To go from a matrix to a quaternion, find the largest of the four numbers first, and divide by that one. Never always by q four.

## chain | 6 · Combining turns, and the big trap

[chain.1 | normal | -]
In lesson one, we combined two turns by multiplying their matrices. The first turn stood on the right, and the new one on the left. We want the same thing for quaternions. There is a product of two quaternions, and the result is again a quaternion, the one for both turns together.

[chain.2 | normal | M&C §2.7, p. 37, Eq. (2.82a); §2.9.3, p. 47, Eq. (2.133)]
You will find the formula in the lesson and in the book. It needs only sixteen small multiplications, while two matrices need twenty seven. Our book writes this product with a small circle and a cross inside. And it is defined in such a way that the order is the same as for matrices. First turn on the right, new turn on the left.

[chain.3 | normal | -]
Let's try it on the book. The first turn was ninety degrees about axis one. Its quaternion is zero point seven one, zero, zero, zero point seven one. The second was ninety degrees about axis three. That is zero, zero, zero point seven one, zero point seven one. Multiply them, with the first turn on the right.

[chain.4 | normal | -]
The result is one half, minus one half, one half, one half. That is the quaternion we wrote down at the beginning, from the single turn about the slanted axis. So two very different ways lead to the same four numbers. I like this moment, because it shows that the pieces really fit together.

[chain.5 | normal | M&C §2.7, pp. 37–38]
And now the trap. There isn't just one quaternion product. There are two. The original one comes from the Irish mathematician Hamilton, who introduced quaternions in eighteen forty four. The other one is the product our book uses, because it is more useful for attitudes. The two formulas look almost the same. They differ in one single place.

[chain.6 | normal | M&C §2.7, p. 37, Eq. (2.83); §2.9.3, p. 47]
But the effect is large. With Hamilton's product, and the matrix that we use here, the order turns around. The first turn then has to stand on the left. If you mix up the two products, you get the other experiment with the book, the one where it stood upright on the table. The numbers look reasonable, no error message appears, and the attitude is wrong.

[chain.7 | normal | M&C §2.7, p. 38]
There is a second difference between sources. We store the scalar part as the last number. Other authors put it first, and call it q zero. So the four numbers zero, zero, zero, one can mean that nothing has turned. Or they can mean half a turn about axis three. It depends only on who wrote them.

[chain.8 | question | -]
You download a library and you want to know which conventions it uses. The documentation says nothing. What do you do?

[chain.9 | normal | -]
You do what we did with the rotation matrices. You test it with a case that you know. Ask the library for the quaternion of a ninety degree turn, and look where the cosine is. Then let it combine our two turns of the book, and compare the result with the matrices. After these two tests, you know more than the documentation.

[chain.10 | normal | -]
In the lesson, you will find the one place where the two products differ. I'm not going to tell you, because it is much better if you discover it with your own numbers.

[chain.11 | key | -]
With the product of this course, quaternions are combined in the same order as matrices. But before you use a quaternion from somebody else, find out which product they use, and where they put the scalar part.

## error | 7 · How far off is the spacecraft?

[error.1 | normal | -]
Now we use all of this for the most common job in attitude control. Your spacecraft should point at a target, but it isn't quite there. You know the attitude that it should have, and you know the attitude that it has. What is the turn between the two?

[error.2 | normal | -]
Your first idea might be to subtract the two quaternions. After all, that is what we do with positions. But the difference of two quaternions is not a turn. It doesn't even have length one. The right question is another one. Which turn takes me from the attitude that I should have, to the attitude that I do have?

[error.3 | normal | M&C §2.7, p. 39, Eqs. (2.91) and (2.95); §2.9.3, p. 46]
For that we need to be able to undo a turn. With matrices, we used the transpose. With quaternions it is even easier. Keep q four, and change the sign of the vector part. That turns the axis around, so it is the same angle in the opposite direction. This is the inverse of a unit quaternion.

[error.4 | normal | M&C §7.2, p. 289, Eq. (7.2)]
Now build the error. First undo the attitude you should have, then apply the attitude you do have. As always, the first step stands on the right. So the error quaternion is q, times the inverse of q reference. If the spacecraft is exactly where it should be, the two cancel, and you get zero, zero, zero, one. No turn, no error.

[error.5 | normal | -]
Let's put in numbers. The spacecraft should be turned by thirty degrees about the vertical axis. In fact it is turned by fifty degrees. The formula gives zero, zero, zero point one seven, zero point nine eight. That is a turn about axis three, and half of its angle has the cosine zero point nine eight. So half is ten degrees, and the error is twenty degrees. Just as it should be.

[error.6 | normal | M&C §2.10, p. 59, Eq. (2.184)]
There is something very useful in these numbers. For small angles, the sine of an angle is almost the angle itself, in radians. So take the vector part and double it. Two times zero point one seven is about zero point three five radians, and that is twenty degrees. The doubled vector part is simply the small turn that is left to do, about each of the three axes.

[error.7 | normal | M&C §7.2, p. 290, Eq. (7.7)]
This is why control engineers like it so much. A simple attitude controller takes these three numbers, multiplies them by a gain, and gives them to the wheels with a minus sign. Large error, large torque. It also brakes with the rotation rate. You will build a controller like that in Module seven.

[error.8 | key | -]
The attitude error is the quaternion you have, times the inverse of the quaternion you want. For small errors, two times its vector part is the turn that is left.

## long | 8 · The long way round

[long.1 | normal | -]
Now imagine that you have built that controller, and it has worked for weeks. One day, the spacecraft is ten degrees away from its target. And it doesn't turn back by ten degrees. It starts to turn the other way, and goes all the way around, by three hundred and fifty degrees. What has happened?

[long.2 | question | -]
You have all the pieces to find the answer. Think of the two signs. What does the controller see when the error quaternion has the opposite sign?

[long.3 | normal | -]
Let's look at our example with the twenty degrees. The error was zero, zero, zero point one seven, zero point nine eight. With the opposite sign, it is zero, zero, minus zero point one seven, minus zero point nine eight. It is the same attitude, and the same error. But the controller looks only at the vector part, and that now has a minus sign. So it pushes in the wrong direction.

[long.4 | normal | M&C §7.2, pp. 290–291]
On our circle, you can see what it does. There are two places where the vector part is zero, one on the right and one on the left. Both of them are the attitude that we want. We start close to the left one. But this controller only comes to rest at the right one. From the left one, it pushes away. So the point goes all the way around to the other side, and the spacecraft arrives after three hundred and forty degrees instead of twenty.

[long.5 | normal | M&C §7.6, p. 313]
This effect has a name. It is called unwinding, as if the spacecraft had to unwind a rope that isn't there. It costs time, and on the way your telescope may sweep across the Sun.

[long.6 | normal | M&C §7.2, p. 291, Eq. (7.12)]
The cure is one small step. Before you use the error quaternion, look at its last number. If it is negative, change the sign of all four. That doesn't change the attitude, but now the vector part belongs to the short way. The book does the same thing, by multiplying with the sign of q four.

[long.7 | normal | M&C §2.9.3, pp. 45 and 47]
The same care is needed when you only want the size of the error. The last number is the cosine of half of the angle. So take the inverse cosine, and double it. With plus zero point nine eight you get twenty degrees. With minus zero point nine eight you get three hundred and forty. Take the absolute value first, and both give you twenty.

[long.8 | normal | -]
And here is one more thing to think about. In lesson one, you saw that the inverse cosine is a bad choice for very small angles. We are using it again here. The lesson text offers a second formula, with the arc tangent. Decide for yourself which one belongs in software that has to point a telescope.

[long.9 | key | -]
Before you use an error quaternion, look at the sign of its last number. If it is negative, change all four signs. Otherwise your spacecraft may take the long way round.

## recap | Recap

[recap.1 | normal | -]
Let's go through it once more. We started with a single turn about a single axis, and packed it into four numbers. The axis times the sine of the half angle, and then the cosine of the half angle. The four squares always add up to one.

[recap.2 | normal | M&C §2.9.3, pp. 45–48]
From there, we built the matrix with nothing but products and sums, and there was no angle where it broke down. For the way back, we looked for the largest of the four numbers. And we learned that every attitude has two quaternions, with opposite signs.

[recap.3 | normal | M&C §2.9.3, p. 47; §7.2, pp. 289–291]
We combined turns with the quaternion product, in the same order as matrices, and we saw that there are two different products in use. Then we computed the error between two attitudes. Its sign decides whether a spacecraft goes the short way or the long way.

[recap.4 | normal | M&C §2.7, p. 38; §2.9.3, p. 46]
Is there a price for all this? A small one. Nobody can look at four numbers and see a spacecraft. You have to keep the length at one. And you have to watch the sign and the conventions. For that, you get a description that never locks and is cheap to compute.

[recap.5 | normal | -]
Now it's your turn. Open the lesson notebook, and turn the frame by seven hundred and twenty degrees. Watch the numbers when it comes home for the first time. Find the place where the two products differ. Then write the six functions, and let the grader test them at one hundred and eighty degrees.

[recap.6 | normal | -]
So far, every attitude today was standing still. But a gyro tells you how fast the spacecraft is turning, perhaps a hundred times per second. How do you turn that into a new quaternion, step by step, without collecting errors? That is lesson four. See you there.
