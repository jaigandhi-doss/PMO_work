# Eight Sleep SKU Schema Proposal

_Date: 2025-09-30T17:30:00.000Z_

## Speakers
- Alex Rakestraw (id: 0)
- Nick Baker (id: 1)
- Alex Rakestraw (id: 2)
- Alanah Anderson (id: 3)
- Bob Kinney (id: 4)
- Andrew Foong (id: 5)

## Transcript

[0.2s] **Alex Rakestraw**: Sam.
[45.9s] **Alex Rakestraw**: Hey, Nick, how's it going?
[47.3s] **Nick Baker**: Oh, it's going okay.
[48.1s] **Nick Baker**: Alex, how are you?
[49.5s] **Alex Rakestraw**: I'm good, man.
[50.3s] **Alex Rakestraw**: I got Sean here with me.
[52.3s] **Alex Rakestraw**: Hey, Nick.
[53.5s] **Nick Baker**: Hey, Sean.
[55.5s] **Alex Rakestraw**: Is that a guardian set?
[57.3s] **Nick Baker**: Yes, it is.
[59.0s] **Nick Baker**: You from Cleveland, Ohio?
[62.1s] **Nick Baker**: Like about an hour south of Cleveland.
[65.1s] **Alanah Anderson**: Nice.
[66.0s] **Nick Baker**: But yeah, they are.
[67.5s] **Nick Baker**: They are playing right now, so.
[70.3s] **Alex Rakestraw**: Yeah, I saw that One of my buddies is from Cleveland as well and he was just hitting up our group message.
[76.4s] **Alex Rakestraw**: I think he's actually at the game.
[78.3s] **Nick Baker**: Oh, nice.
[80.0s] **Nick Baker**: Yeah, my wife was like, because they clinched on Sunday and she's like, so are we going to get tickets?
[84.8s] **Nick Baker**: I was like, I got a really busy week.
[86.8s] **Nick Baker**: We can't do it.
[89.9s] **Alex Rakestraw**: Hey, Alana, nice to meet you.
[91.7s] **Alanah Anderson**: Hi, nice to meet you.
[92.7s] **Alanah Anderson**: How's it going?
[93.9s] **Alex Rakestraw**: Good.
[94.9s] **Alex Rakestraw**: I got Sean here with me.
[97.5s] **Alex Rakestraw**: Obviously you know Nick, but yeah, stoked to be working with you on this.
[101.7s] **Alanah Anderson**: Yeah, excited.
[104.3s] **Alex Rakestraw**: We'll do some intros.
[106.9s] **Alex Rakestraw**: I think Bob is going to join us as well.
[109.8s] **Alex Rakestraw**: SMA just said he was running a little bit late.
[114.2s] **Alex Rakestraw**: Yeah, why?
[115.0s] **Alex Rakestraw**: Actually, why don't we just do some intros now?
[117.7s] **Alex Rakestraw**: There's sma.
[118.5s] **Alex Rakestraw**: Hey, sma.
[120.1s] **Alex Rakestraw**: Hey, what's up?
[122.0s] **Alex Rakestraw**: How much you are chatted a few times over.
[128.5s] **Alanah Anderson**: Yeah, how's it going?
[131.3s] **Alex Rakestraw**: Oh, he's got the eight sleep merch on.
[134.6s] **Alex Rakestraw**: Indeed.
[135.4s] **Nick Baker**: You gotta rep the brand.
[136.5s] **Alanah Anderson**: I like it.
[137.2s] **Alanah Anderson**: I don't even have a hat, so it's impressive.
[142.1s] **Nick Baker**: I stole it.
[143.3s] **Alex Rakestraw**: Don't tell anyone.
[145.0s] **Nick Baker**: We could probably find you a hat.
[146.7s] **Nick Baker**: Alana, I want the black on black hat.
[150.7s] **Alex Rakestraw**: I also would like to send black on black hat.
[152.9s] **Alex Rakestraw**: I will gladly trade mine.
[154.5s] **Bob Kinney**: There's no commodities.
[157.2s] **Nick Baker**: I don't think I have the black on black.
[159.4s] **Alanah Anderson**: That's the exclusive one.
[162.7s] **Nick Baker**: It's all about who you know.
[168.0s] **Alex Rakestraw**: Well, Sma, I was just saying this is Alana's first meeting with the team.
[173.4s] **Alex Rakestraw**: I'd love to just take a second to, you know, introduce ourselves and kind of the project as a whole.
[178.7s] **Alex Rakestraw**: I don't know exactly how much.
[180.0s] **Alex Rakestraw**: Alana, you have context on the DOS catalog project.
[185.0s] **Alanah Anderson**: Not too much like a few sentences from Andrew.
[187.8s] **Alanah Anderson**: So context would be good.
[189.4s] **Andrew Foong**: Awesome.
[191.7s] **Alex Rakestraw**: Cool.
[192.4s] **Alex Rakestraw**: So I'm Alex.
[194.1s] **Alex Rakestraw**: I'm one of the product leads over here at dos.
[197.0s] **Alex Rakestraw**: We are an adaptive ERP company, so doing a lot of business process software, but specifically we are creating a unified catalog for eight sleep that will help visualize the mapping and unmapping of bundles across channels for fulfillment, demand, et cetera.
[217.5s] **Alex Rakestraw**: And then very specifically, right now we are focused on a SKU and hardware system that will allow for a single source of truth between China, the 3 PLs and then also the demand like shipping functions.
[234.3s] **Alex Rakestraw**: And specifically we wanted to bring this meeting together to chat about something that we had kind of seen coming around the corner on the SKU side.
[243.5s] **Alex Rakestraw**: But I'll let my colleague Sean introduce himself as well.
[246.0s] **Alex Rakestraw**: Yep, also on the product team.
[247.9s] **Alex Rakestraw**: Has been a really fun last couple of weeks working with eight sleep on the catalog project.
[253.8s] **Alex Rakestraw**: And yeah, we're really excited about all the tremendous improvements.
[257.3s] **Alex Rakestraw**: We believe it will, you know, help across the company from reporting to finance and fulfillment to even the website as well.
[264.1s] **Alex Rakestraw**: So yeah, we're really excited to talk about a new SKU schema proposal that we'll go through today and hopefully provide a lot of structure to our ever growing product catalog.
[275.6s] **Alanah Anderson**: So sweet.
[277.8s] **Alanah Anderson**: Sounds good.
[279.6s] **Alex Rakestraw**: Cool.
[283.1s] **Alanah Anderson**: Context on myself too.
[284.9s] **Alanah Anderson**: I'm just a product manager on the website so I yeah help to manage some of the SKUs.
[292.0s] **Alanah Anderson**: Not that I want to, but I just stripe.
[297.8s] **Nick Baker**: Wow.
[298.9s] **Alanah Anderson**: And the only technical one kind of I don't know.
[302.1s] **Alanah Anderson**: But Devin user.
[305.1s] **Alanah Anderson**: The best and the worst.
[306.0s] **Alanah Anderson**: Yeah, that's true.
[306.6s] **Alanah Anderson**: Big Devon user.
[309.0s] **Alanah Anderson**: But yeah, so excited to hear about the work that you guys are doing.
[315.2s] **Alex Rakestraw**: That's awesome.
[316.4s] **Alex Rakestraw**: And yeah, please jump in at any time.
[318.8s] **Alex Rakestraw**: Especially because we are focused mostly on the supply side of things right now.
[322.2s] **Alex Rakestraw**: But like, you know, we're always looking to test our assumptions and you know, you know, as a PM too, like one of the best things you can learn is the fact that like, you know, someone's got some new way to use it or someone saw similarity you could have never seen.
[333.9s] **Alex Rakestraw**: So did very much an informal discussion today about something that you know, again, we had just seen coming around the corner.
[341.1s] **Alanah Anderson**: Cool, sounds good.
[344.5s] **Alex Rakestraw**: Hey.
[345.4s] **Alex Rakestraw**: Hey Andrew, do you know.
[346.8s] **Alex Rakestraw**: Do you know if Bob is going to join us?
[354.2s] **Andrew Foong**: Let me see.
[354.8s] **Andrew Foong**: Did he accept us?
[355.7s] **Alex Rakestraw**: He did.
[356.5s] **Andrew Foong**: Let me ping just in case he's an emergency.
[367.9s] **Andrew Foong**: Okay, maybe we continue and skip over Bob's stuff.
[372.9s] **Alex Rakestraw**: Yeah, absolutely.
[375.1s] **Alex Rakestraw**: Cool.
[376.7s] **Alex Rakestraw**: I'll share my screen.
[377.7s] **Alex Rakestraw**: And sorry if my wi fi is kind of going in and out.
[380.9s] **Alex Rakestraw**: Our office has been having some issues with that.
[383.4s] **Alex Rakestraw**: The audio is typically pretty good, but I might just have to turn off my video at some point.
[389.1s] **Alanah Anderson**: Cool, cool.
[392.5s] **Alex Rakestraw**: Okay.
[394.1s] **Alex Rakestraw**: Oh, there's Bob.
[395.2s] **Alex Rakestraw**: Hey Bob, you're on mute.
[401.3s] **Bob Kinney**: So I am.
[402.3s] **Bob Kinney**: Every tool decides to do default things with muting.
[407.5s] **Alex Rakestraw**: So we got two out of the seven of us wearing baseball gear and it's not even October.
[413.0s] **Alex Rakestraw**: What's going on here?
[415.5s] **Bob Kinney**: Well, I mean some of our baseball teams are actually in the playoffs, so.
[419.0s] **Alanah Anderson**: Yeah, Red Sox, Yankees.
[423.5s] **Bob Kinney**: First time in a while for me, so.
[426.9s] **Alex Rakestraw**: That's so cool.
[428.1s] **Bob Kinney**: I'm actually also going like I live in Seattle and I'm actually going to the.
[431.4s] **Bob Kinney**: I'm actually going to game one of the alds.
[433.8s] **Alex Rakestraw**: Really?
[434.5s] **Alex Rakestraw**: Yep.
[435.6s] **Alanah Anderson**: Whoa, that's cool.
[437.6s] **Alex Rakestraw**: My, My brother in law will be there.
[439.9s] **Alex Rakestraw**: He is 24 and likes going for the cheap beer.
[443.8s] **Alex Rakestraw**: So, you know, if someone, if someone runs onto the field, no relation.
[448.4s] **Alex Rakestraw**: Gotcha.
[450.7s] **Alex Rakestraw**: Awesome.
[452.6s] **Alex Rakestraw**: But yeah, so I'll jump right in.
[455.2s] **Alex Rakestraw**: So one of the hallmarks of the catalog project has been to understand the SKU creation schema that has led to, you know, the rules that we know of in the catalog for things like certain digits for sizes, certain digits for models, letters for regions, etc.
[473.8s] **Alex Rakestraw**: And we got a great introduction to these patterns from the China team.
[478.2s] **Alex Rakestraw**: And we started trying to map these patterns as we wanted to create an automated system for creating new SKUs.
[485.6s] **Alex Rakestraw**: And what we realized is that there were some areas where there were foreseeable digit conflicts on SKUs.
[495.2s] **Alex Rakestraw**: So some of those conflicts, for example, are in the Core bundle versus Hub because it's 105x1 and then 1x50x.
[508.0s] **Alex Rakestraw**: There is a potential conflict coming in a few generations around the pod 11 hub.
[514.0s] **Alex Rakestraw**: You have a digit overflow where you have 10 5, 11, which has already been used for a queen bundle earlier.
[522.5s] **Alex Rakestraw**: And you know, again, this isn't a tomorrow problem, but it's just something that we can see coming down the pipe and the more that we looked across the catalog or that we saw some of these other conflicts.
[533.9s] **Alex Rakestraw**: Just another example is the adjustable base versus ultra bundle.
[537.6s] **Alex Rakestraw**: At the B21 base, you would have a digit conflict with an integer overflow on 1190 x which is already in use for the Ultra bundle pod 4.
[548.7s] **Alex Rakestraw**: So, you know, it's the kind of thing that we can see happening just because 8 sleep is growing so quickly and.
[555.0s] **Alex Rakestraw**: And also because the product generations and product lines will continue to expand.
[562.2s] **Alex Rakestraw**: What we found when we root caused this is the sort of tension between counters and classifiers that are being used side by side in SKUs.
[571.9s] **Alex Rakestraw**: And this is one of the classic data management problems where you don't want to have, you know, the word queen in the middle of every sku because.
[586.6s] **Andrew Foong**: Oh, Alex, you're breaking up.
[589.2s] **Alex Rakestraw**: Oh no.
[589.7s] **Alex Rakestraw**: Am I breaking up?
[590.9s] **Alex Rakestraw**: Okay, here, I'll turn video.
[595.7s] **Alex Rakestraw**: Is that better?
[597.3s] **Alex Rakestraw**: Yeah.
[598.2s] **Alex Rakestraw**: Okay, great.
[600.6s] **Alex Rakestraw**: What was the last thing that you guys heard?
[603.2s] **Alanah Anderson**: Queen.
[605.1s] **Alanah Anderson**: That's not what you were saying about.
[606.3s] **Alex Rakestraw**: It of the band, but yeah.
[613.9s] **Alex Rakestraw**: So this is a classic data management problem where you have classifiers and counters that are used side by side.
[620.3s] **Alex Rakestraw**: So, you know, you don't want to have the word queen in the middle of every sku.
[624.3s] **Alex Rakestraw**: You want to replace it with a number so that the SKU is more convenient.
[627.5s] **Alex Rakestraw**: And, you know, it's machine readable anyways, so it doesn't really matter.
[630.3s] **Alex Rakestraw**: But then placing it next to numbers that count up sequentially means that you have integer overflow that isn't just caused by, you know, numbers counting 1, 2, 3, 4, 5 across the skews.
[642.8s] **Alex Rakestraw**: You have something that goes to 11 overflowing into something that's meant to be a zero for the size.
[648.0s] **Alex Rakestraw**: And then all of a sudden you need a whole digit across the line.
[653.2s] **Alex Rakestraw**: What we wanted to propose, and you know, again, this is very much thinking ahead and something for this small group to chew on, is a new SKU architecture that we think solves some of these conflicts and also creates a legible and intuitive system for creating new SKUs going forward.
[675.6s] **Alex Rakestraw**: What this does is incorporates all of the different information classifiers that we've seen used across the catalog.
[683.8s] **Alex Rakestraw**: And it also represents the slices that are available for things like business intelligence, marketing, and also product lifecycle management at the factory.
[692.9s] **Alex Rakestraw**: And the architecture looks as such.
[695.8s] **Alex Rakestraw**: You have the product line, in this case a cover bundle, the product release in this case, you know, fourth generation, a letter for size instead of a number, a model, so in this case the A17 and then A similar convention to what's currently being used for the region and the engineering version.
[719.6s] **Alex Rakestraw**: And this can be represented with hyphens in the middle.
[724.4s] **Alex Rakestraw**: This can also be collapsed into a typical skew, so it looks something like that.
[733.2s] **Alex Rakestraw**: But the whole, the whole purpose of this exercise was us wanting to raise something that we saw kind of coming down the pipe and also to avoid a game of snake as new SKUs are created in year, you know, 7, 8, 9, 10 of 8, sleep.
[754.9s] **Alex Rakestraw**: So just love to get, you know, initial reaction.
[758.4s] **Alex Rakestraw**: Is it something you guys have seen before or talked about internally?
[762.3s] **Alex Rakestraw**: Sure.
[762.8s] **Nick Baker**: I mean, so I can give some feedback because I, I would say I'm probably one of the handful of people within the company who can like identify a product strictly by the SKU number.
[774.2s] **Nick Baker**: I think that this obviously takes some of the decoding out of it, which is nice.
[782.0s] **Nick Baker**: And it makes everything just like really straightforward because there are some logical inconsistencies like you're talking about, for example, the A19 hub versus the A17B hub.
[795.0s] **Nick Baker**: We go from what, 10, 500?
[799.1s] **Nick Baker**: Or even though we're in the fifth generation pod to then 11, 504 within a generation, neither one being particularly representative of the generation we're in.
[813.6s] **Nick Baker**: So, you know, I think that it makes everything a lot more obvious.
[816.5s] **Nick Baker**: I'd be curious, has this been presented at all to anybody on the China team?
[821.4s] **Nick Baker**: I guess, particularly Jackie's team, because he does kind of own the SKU numbering and formatting and stuff like that.
[828.7s] **Nick Baker**: So I was curious what his feedback is, if anything yet.
[835.3s] **Alex Rakestraw**: Yeah, we, we wanted to use this group to sort of, you know, cast our hypothesis before we took it to Jackie.
[842.2s] **Alex Rakestraw**: So he, he hasn't seen it yet.
[844.9s] **Alex Rakestraw**: And you know, this is not us like pre selling or anything.
[847.7s] **Alex Rakestraw**: This is purely like, we wanted to know if you guys had heard this before or if, you know, the China team had raised this or even, you know, what you're just mentioning with the Hub versions, like if that was a pain point that had come up in other discussions around the catalog internally.
[863.3s] **Nick Baker**: It's definitely a pain point.
[865.2s] **Bob Kinney**: I mean, it's definitely a pain point.
[867.3s] **Bob Kinney**: Nick and I were actually just having a limitation about, about SKUs not being consistent.
[873.7s] **Bob Kinney**: So I mean like, that's kind of like the sort of meta problem of not having a defined schema that like just tells you what, what your SKU is for the new product.
[885.1s] **Bob Kinney**: So I, I'm, I'm all for it, I think to next point, like, I think the, the sell.
[891.3s] **Bob Kinney**: The selling point or the, the people I think that you most have to sell on this idea is going to be Jackie's tea.
[898.2s] **Alex Rakestraw**: Yep.
[899.8s] **Nick Baker**: But, you know, and I, I guess I would wonder, like, are there any concerns about like.
[907.4s] **Nick Baker**: Because one thing that we do thus far have consistency on is like the number of characters.
[915.9s] **Nick Baker**: So obviously they're mostly numerical.
[918.1s] **Nick Baker**: We've introduced, I guess we use Alphabet characters for like region, but if it was like cover, hub, base, whatever, like, do they have any reservations about consistency of length or anything like that?
[932.8s] **Nick Baker**: Or I guess like two letter sizes, like super King or whatever.
[938.4s] **Nick Baker**: Cali King.
[939.7s] **Nick Baker**: So, and I guess there's a simplification there where you just use the first letter instead of both letters, like C for Cali King or whatever.
[947.5s] **Nick Baker**: Although I guess we have to envision what we would do for a conflict there if we had like two S's or something.
[954.5s] **Nick Baker**: I don't know what it would be.
[956.0s] **Nick Baker**: But broadly speaking, I think it's to everybody's benefit to have a skew be much more kind of at its face, like clear what it is as opposed to again having to sort of like decode it.
[970.4s] **Nick Baker**: So I'm Broadly speaking, I'm in favor of it.
[974.0s] **Nick Baker**: This wouldn't, I would have no objections to this.
[978.3s] **Nick Baker**: I think it makes everybody's life a little easier or at least anybody who's managing like warehouse skus in any capacity.
[987.8s] **Alex Rakestraw**: Definitely.
[990.0s] **Alex Rakestraw**: Alana, any thoughts from your side on the website and demand part of this?
[996.1s] **Alanah Anderson**: No, I have no, no qualms about any fulfillment screws so sounds good to me.
[1005.8s] **Alex Rakestraw**: The quick question I had is, I mean there's a huge exercise right now in distinguishing the supply side to demand side skew mapping.
[1016.3s] **Alex Rakestraw**: Would there be a benefit here to.
[1018.6s] **Alex Rakestraw**: I know, I know with the demand side we have multiple supply side skus that can fulfill the same demand skew.
[1026.7s] **Alex Rakestraw**: Is there any benefit in trying to kind of converge schemas so that I see Bob shaking his head no, because.
[1035.6s] **Bob Kinney**: There'S always going to be situations where we're going to want to fulfill things that don't match.
[1043.4s] **Bob Kinney**: So like we will continue to sell, sell the previous version of the product on the website when we do a generation rev but then when we run out of stock we'll just start fulfilling with the next next provision.
[1059.8s] **Bob Kinney**: We oftentimes because of inventory management have to ship a full bundle to a customer when they only ordered a cover because we just, we want to get the thing to the customer as quickly as possible.
[1074.7s] **Bob Kinney**: So there's a whole bunch of like scenarios where we still need a backdoor to be able to say that like there are other options that can fulfill a product.
[1084.2s] **Bob Kinney**: So while this does move more towards a like a default sort of mapping where you could say okay, anything that is cover four can fulfill a Cover four order by default.
[1095.8s] **Bob Kinney**: And that does simplify like the base mappings they're always needs to be some opportunity to add additional overrides for lack of a better term.
[1106.5s] **Alex Rakestraw**: Understood.
[1107.1s] **Alex Rakestraw**: Okay, that makes sense.
[1111.4s] **Nick Baker**: Bob, on a side note, one thing that I am kind of currently pushing for for pod 6 is to not, not have any POD covers physically bundled at all.
[1121.4s] **Nick Baker**: It's a conversation at least.
[1125.5s] **Bob Kinney**: Big thumbs up.
[1126.3s] **Alex Rakestraw**: Yeah, I know, I know.
[1127.6s] **Bob Kinney**: That'll make your life easier to not have to manage the two different kinds of inventory.
[1131.6s] **Nick Baker**: Send some thumbs up to Joe because he's the one weighing the, the weighing the options here.
[1137.5s] **Nick Baker**: Yeah, I just firmly established what side I'm on.
[1146.5s] **Nick Baker**: I guess I feel like I got another question but I lost track of it now.
[1153.4s] **Nick Baker**: Oh yes, would the idea here and obviously again this would be contingent on like Jackie's team's buy in but obviously they, they have.
[1163.1s] **Nick Baker**: I don't know if it's obvious to, to the DOS team, but the product view numbering is already kind of set up through the Pod 6 generation.
[1175.6s] **Nick Baker**: Would the intention be that we basically replace anything that's not already in production with a new, with.
[1182.7s] **Nick Baker**: With sort of the new format or would we that.
[1187.3s] **Nick Baker**: I guess it would be kind of up to them on how they wanted to handle it.
[1189.7s] **Nick Baker**: But I'd be curious what the kind of thinking on DOS's side is because to me it's like we only reap the benefits once this is in production.
[1199.4s] **Nick Baker**: So it's theoretical.
[1201.0s] **Nick Baker**: It doesn't, you know, there's no, nothing really gained there.
[1204.8s] **Nick Baker**: So yeah, just curious about that.
[1209.8s] **Alex Rakestraw**: Any thoughts on the linkage there?
[1213.0s] **Alex Rakestraw**: Yeah, from going from like current state to this new schema, I think it would have to originate like moving forward.
[1223.9s] **Alex Rakestraw**: Right.
[1224.2s] **Alex Rakestraw**: We can't go and relabel everything in the field.
[1226.9s] **Alex Rakestraw**: That would be a pretty cumbersome task.
[1230.5s] **Alex Rakestraw**: So like four new SKUs I would imagine.
[1234.8s] **Alex Rakestraw**: And then we could also give like the DOS internal SKU naming backwards across our previous products.
[1241.7s] **Alex Rakestraw**: But it's really going to be beneficial, like forward looking.
[1244.8s] **Alex Rakestraw**: Yeah, our, our goal here is, you know, obviously to have another conversation with Jackie and the China team about this and you know, maybe some of the same pain points will come up, especially around the future, like versioning conflicts.
[1258.7s] **Alex Rakestraw**: But yeah, we don't want to be in a world where we tried to introduce a new standard and now we just have two standards.
[1265.9s] **Alex Rakestraw**: It's a little bit of like, you know, either there's a new schema or we just continue to map the old schema.
[1272.3s] **Alex Rakestraw**: And even though, you know, legibility is a concern with it, ultimately, you know, the UPC linkage to a SKU is all that really matters.
[1281.1s] **Alex Rakestraw**: And we just want to make sure that like the same SKU that's coming off the factory is the one that's holding the upc.
[1287.9s] **Nick Baker**: Sure.
[1288.2s] **Nick Baker**: Yeah.
[1288.5s] **Nick Baker**: I guess what I'm just getting at is like part of the buy in from the China team is going to have to probably be like to change things that are already on paper now.
[1298.5s] **Nick Baker**: They're not in production.
[1299.8s] **Nick Baker**: But like the Pod 6 generation, like those are already defined.
[1304.7s] **Nick Baker**: So we would have to get them to not only buy on this is like a future concept, but to kind of change some of the existing work that they already have in place.
[1313.9s] **Nick Baker**: Yeah, I say that as somebody who's in favor of it.
[1317.2s] **Alex Rakestraw**: So yeah, it's a good call out.
[1320.3s] **Alex Rakestraw**: When, when is Pod 7 starting to draft?
[1324.3s] **Nick Baker**: I mean, I would assume there's no somebody override me if I'm wrong, but I would assume there's no intention for Pod 7 until at least 2027, so.
[1334.7s] **Nick Baker**: So Pod 6 would presumably be 2026, although I'm not quite sure what our current timeline is.
[1341.8s] **Nick Baker**: But again, if this is like, strictly theoretical and we don't implement it by the next product generation, then we're, I don't know, year and a half, maybe closer to two years away from reaping the benefits.
[1353.3s] **Nick Baker**: And it doesn't do us a lot of good.
[1354.6s] **Nick Baker**: So it would be something.
[1355.7s] **Nick Baker**: We'd have to get everybody's buy in over the next couple months, at the very least, not sooner, so that we can start kind of re, you know, basically updating our catalog for Pod 6.
[1370.9s] **Alex Rakestraw**: Yep.
[1372.3s] **Alex Rakestraw**: The.
[1372.9s] **Alex Rakestraw**: The internship and the organizational points are well taken.
[1375.5s] **Alex Rakestraw**: It's.
[1377.1s] **Alex Rakestraw**: It's definitely a long lead time.
[1383.3s] **Nick Baker**: Cool.
[1385.1s] **Alex Rakestraw**: Sean, anything else from your side?
[1387.5s] **Alex Rakestraw**: Nope, nothing from my side.
[1389.1s] **Alex Rakestraw**: I think it was good to, you know, get your guys feedback on and we understand there's a lot of change that actually has to happen.
[1396.3s] **Alex Rakestraw**: We could fully roll this out, but just.
[1398.7s] **Alex Rakestraw**: Just glad to hear this alignment, at least from the.
[1400.5s] **Alex Rakestraw**: The web and fulfillment side.
[1402.7s] **Alex Rakestraw**: Yep.
[1406.1s] **Alex Rakestraw**: Cool.
[1408.0s] **Alex Rakestraw**: Yeah, that was.
[1408.6s] **Alex Rakestraw**: That was all from us.
[1409.5s] **Alex Rakestraw**: Thanks for jumping on.
[1410.5s] **Alex Rakestraw**: This was again, seeing around corners, but, you know, combination of lead time plus the conflict still being a generation or two or three out of means that, you know, I think this is ultimately something that is relatively low priority, at least for, you know, phase one and phase two of the catalog here.
[1430.7s] **Andrew Foong**: I think that makes sense.
[1433.4s] **Nick Baker**: Yeah.
[1434.1s] **Andrew Foong**: I think we can put it on Jackie's radar and bring it up again before the next product development cycle comes up.
[1444.1s] **Alex Rakestraw**: Yep.
[1444.6s] **Alex Rakestraw**: Aligned on that.
[1446.1s] **Alex Rakestraw**: Cool.
[1446.9s] **Andrew Foong**: Sounds good.
[1448.4s] **Alex Rakestraw**: Cool.
[1448.8s] **Andrew Foong**: Thanks.
[1449.2s] **Andrew Foong**: Being proactive with this great stuff.
[1452.2s] **Alex Rakestraw**: Yeah, of course.
[1453.5s] **Alex Rakestraw**: Always want to try to make something easier if we can.
[1457.5s] **Alex Rakestraw**: Cool.
[1458.0s] **Andrew Foong**: Thanks all.
[1460.1s] **Alex Rakestraw**: Thanks everyone.
[1461.0s] **Alex Rakestraw**: Bye.
