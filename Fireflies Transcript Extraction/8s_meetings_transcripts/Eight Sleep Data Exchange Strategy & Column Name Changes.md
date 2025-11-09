# Eight Sleep Data Exchange Strategy & Column Name Changes

_Date: 2025-10-30T16:00:00.000Z_

## Speakers
- Sma Chu (id: 0)
- Andrew Foong (id: 1)
- Shaan Ahuja (id: 2)

## Transcript

[124.0s] **Sma Chu**: Hey, I don't know if you saw, they said they're running behind.
[126.6s] **Andrew Foong**: Oh, okay.
[130.2s] **Andrew Foong**: Yeah, no problem.
[132.2s] **Sma Chu**: I just got home.
[135.1s] **Andrew Foong**: Oh, nice man.
[136.8s] **Andrew Foong**: You must retire.
[139.0s] **Sma Chu**: Yeah, a bit.
[139.7s] **Sma Chu**: But on the plane I think I got through.
[142.2s] **Sma Chu**: I think base is going okay.
[145.1s] **Sma Chu**: So nice.
[146.4s] **Sma Chu**: At this point the rest of the products, there's so much less cardinality.
[149.7s] **Sma Chu**: So great.
[151.9s] **Andrew Foong**: I'm actually having base issues now.
[155.2s] **Sma Chu**: Oh, what happened with the physical product?
[158.2s] **Andrew Foong**: We were testing the fucking offline mode.
[161.3s] **Sma Chu**: Oh God.
[165.0s] **Andrew Foong**: Yeah.
[165.5s] **Sma Chu**: And then that was solved.
[167.6s] **Andrew Foong**: Well we're so it's like phase two which is the WI fi, but I'm going to try from the iOS device.
[180.3s] **Andrew Foong**: That's just super annoying.
[184.3s] **Andrew Foong**: But this is why we test suppose.
[188.6s] **Sma Chu**: Wait, I thought all the new pods already didn't have this issue.
[191.5s] **Sma Chu**: I thought it was only pod threes that had the issue.
[196.1s] **Andrew Foong**: No, I don't think Pod 3 can use base.
[199.0s] **Sma Chu**: Oh, okay, never mind.
[200.6s] **Sma Chu**: I don't know where I got that from.
[201.8s] **Sma Chu**: I might be just tired.
[205.6s] **Andrew Foong**: Unplug base and plug back in after 30 seconds.
[231.7s] **Andrew Foong**: How's your flight though?
[236.8s] **Sma Chu**: Productive, I think.
[239.2s] **Andrew Foong**: Nice.
[240.4s] **Sma Chu**: Otherwise I got a little bit of sleep but.
[245.9s] **Sma Chu**: Oh, I think I could get this over the life.
[250.9s] **Sma Chu**: Oh, take care of myself.
[258.6s] **Sma Chu**: But yeah, I don't know, it's weird, it's like, it's just, it's just like bird by bird, like I don't know how to go through it faster.
[266.5s] **Sma Chu**: I was actually talking about this with Kevin a little bit and how like, you know, has he been able to use Devin for what he's working on and like same for me, it's like, like there's like these little auto tasks I can give it, but like some of this stuff it's just like I have to like know what I'm even thinking first before I can give it to it, you know?
[283.8s] **Sma Chu**: Yeah.
[284.4s] **Andrew Foong**: I was talking to some guys in Cloud Sub Agents and he basically has one plan outlet he needs first, then he hasn't.
[297.4s] **Andrew Foong**: Hey, can you hear me?
[298.6s] **Sma Chu**: You just cut out for like 10 seconds.
[300.2s] **Sma Chu**: That was weird.
[302.0s] **Andrew Foong**: Weird.
[303.4s] **Andrew Foong**: I was talking to some other guys using Claude.
[305.2s] **Andrew Foong**: Sub agents.
[306.5s] **Sma Chu**: Yeah.
[307.0s] **Andrew Foong**: And he has one basically create the spec for him for what he wants to do.
[313.0s] **Andrew Foong**: So maybe that's like what we need to do in our end.
[317.0s] **Sma Chu**: Yeah, I think it's just, it's just like I can't evaluate it until I even know if it's good, you know what I mean?
[322.9s] **Sma Chu**: Yeah, I guess if it can help me speed up the part where I'm iterating against it, I suppose that that's better.
[332.0s] **Shaan Ahuja**: Hello?
[332.5s] **Sma Chu**: Yeah, okay, I'll try.
[333.2s] **Sma Chu**: I'll look into that and try that out.
[335.3s] **Sma Chu**: Hey, what's up, Sean?
[336.7s] **Shaan Ahuja**: Hey.
[337.7s] **Shaan Ahuja**: Saw the comments about the performance and the performance issues or can you add a bit of color on that, Andrew?
[347.9s] **Andrew Foong**: The what?
[349.4s] **Shaan Ahuja**: There was comment about something that needs to.
[351.0s] **Andrew Foong**: Oh, performance issue.
[352.1s] **Andrew Foong**: Yes.
[354.2s] **Andrew Foong**: Small mentioned yesterday that the dumps you guys are giving us are now taking 30 minutes to load.
[361.2s] **Andrew Foong**: So I think we should do something about the data exchange strategy.
[367.1s] **Shaan Ahuja**: Okay.
[367.8s] **Andrew Foong**: And then the other thing is the column name changing.
[369.8s] **Andrew Foong**: We need to think of a better thing for that because if you guys change column names and it breaks the data pipeline, that is no bueno.
[378.0s] **Sma Chu**: Okay.
[379.8s] **Shaan Ahuja**: In terms of the column change process, that's something we can implement immediately.
[385.1s] **Shaan Ahuja**: And sma, I have a.
[387.4s] **Shaan Ahuja**: Have an inclination to.
[388.8s] **Shaan Ahuja**: When I see a column that is not named properly and it's confusing, I change it because, you know, we don't have many customers who we have this data sync set up with.
[397.7s] **Shaan Ahuja**: So it's just a habit that I need to revert and anytime I'm adding or mostly changing a column, I have to let you know.
[405.4s] **Shaan Ahuja**: And like that's just an internal rule that we will set for hsl.
[408.9s] **Sma Chu**: Yeah, yeah.
[411.0s] **Sma Chu**: I think one, one, one thing I'd be curious and I can go back to Simon about this is like, since you're changing, what's interesting is you're changing the name and that's affecting it downstream.
[424.2s] **Sma Chu**: But I'd assume that you have some sort of ID in the back end for what that column is so that there's still persistence.
[431.7s] **Sma Chu**: And I wonder if it's like if we can get the column name and the id because then I can just say that this ID always means this because none of the changes so far are like.
[444.9s] **Sma Chu**: None of these are changes that like should break.
[447.5s] **Sma Chu**: It actually affected the schema in that sense.
[449.4s] **Shaan Ahuja**: Yeah, I'm not deleting a foreign key or primary key.
[452.1s] **Sma Chu**: Right.
[452.3s] **Sma Chu**: Exactly, exactly.
[453.9s] **Shaan Ahuja**: So we definitely, obviously our columns have UUIDs.
[458.2s] **Shaan Ahuja**: I believe what's causing the breakage is we use slugs that are based off of column names to like, that's how we make our JSON readable.
[468.4s] **Shaan Ahuja**: So LLMs can interact with it.
[470.9s] **Shaan Ahuja**: I think for the data syncs we need to not use slugs.
[474.9s] **Shaan Ahuja**: We will use the uid.
[477.0s] **Shaan Ahuja**: So I can talk with, I can talk to Simon about that in terms of.
[480.9s] **Sma Chu**: And then obviously we need the mapping for those.
[483.3s] **Shaan Ahuja**: Yes, of course.
[485.8s] **Shaan Ahuja**: And then in terms of the performance, I can talk with him as well.
[489.1s] **Shaan Ahuja**: But I understand this is like, yes, this is super important, but It's a fast follow to all the data resolutions and the integrations.
[502.1s] **Sma Chu**: I, I think so, I think we can survive for now without it just to get to version one and I think I was just telling Andrew, I think again so far I'm still as, I, as of what I got through last night I was able to figure out I think all the issues with like the base product.
[518.5s] **Sma Chu**: It looks like right now it's just making sure that things are updated appropriately like those product lines.
[524.1s] **Sma Chu**: Yeah, what I mean so I think stuff aside.
[528.1s] **Sma Chu**: Yeah, I think that stuff aside, so far everything's looking clean.
[530.7s] **Sma Chu**: I don't think there's like sort of a major like schema gap and yeah, okay.
[539.6s] **Shaan Ahuja**: In terms of my tactical updates and where we're at with data completeness, the sweep and integrations.
[547.2s] **Shaan Ahuja**: So I got through generations and rich variants yesterday.
[551.3s] **Shaan Ahuja**: Obviously we wanted to get through more.
[553.1s] **Shaan Ahuja**: So today will be another eight sleep grind day.
[555.9s] **Shaan Ahuja**: I want to be extremely realistic about timeline for integrations.
[559.7s] **Shaan Ahuja**: I know we wanted to get this done this week.
[562.1s] **Shaan Ahuja**: Here's what I propose.
[563.0s] **Shaan Ahuja**: I want to be testing with, I want to have another test session with Bob and Ryan to make sure that, you know, our schemas are right, that we can, we have, we take into account prices properly.
[576.3s] **Shaan Ahuja**: But what we're going to need to be ready to turn on production is that full demand supply mapping as well as a full backfill from both stripe and ship.
[589.4s] **Shaan Ahuja**: And so the goals for this week I want to reframe to full data completeness from supply side, full data completeness from demand side a updated mapping which will enrich our existing database and the integrations schema wise are ready to go in terms of backfilling all the IDs and actually switching things to production.
[613.2s] **Shaan Ahuja**: I don't want to rush that just yet.
[616.6s] **Shaan Ahuja**: I would propose that we plan to have the switch on Monday or Tuesday of next week but just we're at Thursday and I don't know if the heroic effort of an all nighter is worth the energy spent but of course this is, you know, we need to close out phase one and it's, it's your call.
[637.8s] **Shaan Ahuja**: Like if, if we want to do the sprint, I'm happy to do it but if, if I were to work normal hours and you know, involve someone else, it's not going to happen and probably till Monday or Tuesday for us to be fully ready.
[653.9s] **Sma Chu**: Okay, I actually am still confused, sorry.
[657.0s] **Sma Chu**: What needs to get done?
[657.8s] **Sma Chu**: Still on the, on that end it's.
[661.7s] **Shaan Ahuja**: The testing with the SKU mapping workflow and Also, it's detangling this existing SKU mapping data that that exists.
[672.6s] **Shaan Ahuja**: And sma, you and I went through that with Bob.
[674.9s] **Shaan Ahuja**: It is like there's sometimes a meta skew means one thing, it means a component, other times it's a alias and we have to like normalize all that data.
[686.8s] **Shaan Ahuja**: There's going to be differences between stripe and ship.
[689.5s] **Shaan Ahuja**: Basically, when we designed the initial interface and the demand skew table structure, there were some assumptions that stripe and ship had perfect alignment, that like meta skews and components were different objects but you know, they're being described as the same.
[706.7s] **Shaan Ahuja**: I just need more buffer time to make sure I understand the schemas completely and that our workflows will reflect this.
[713.7s] **Shaan Ahuja**: And then also can.
[715.5s] **Andrew Foong**: Can you and Alex split up also to.
[719.5s] **Andrew Foong**: To do this or is that you're both going to be working on the cleanup?
[722.8s] **Shaan Ahuja**: I can talk with Alex and make sure he has the bandwidth as he's dealing with another fire for it.
[729.1s] **Andrew Foong**: Okay.
[729.8s] **Shaan Ahuja**: I mean, I think here's.
[732.6s] **Shaan Ahuja**: Yeah.
[733.5s] **Andrew Foong**: Here's how you really approach things like this.
[737.1s] **Shaan Ahuja**: Yeah.
[737.5s] **Andrew Foong**: The date of cleanup.
[738.6s] **Andrew Foong**: Super important.
[739.4s] **Andrew Foong**: Like, so I agree with your prioritization.
[742.5s] **Andrew Foong**: The other piece of it is if there's time or like things that we need from Bob and Ryan because they're like, you know, they're still part of hp, but they're external to this working squad.
[755.4s] **Andrew Foong**: Like if we get that kicked off in the background at all, like if that's something like if you need updated mappings or something like that and Bob Ryan provide it, then you should ask them to do that.
[770.2s] **Andrew Foong**: Like now.
[771.6s] **Shaan Ahuja**: Yeah, like if, if I can get, if we ask for everything up front and I can go from supply side completeness this morning to demand side hours and then straight into the integrations.
[782.8s] **Shaan Ahuja**: There's, there's a.
[783.7s] **Shaan Ahuja**: If we have all the information ready, you know, it actually.
[786.2s] **Andrew Foong**: Yeah.
[786.7s] **Andrew Foong**: I don't want you to also like rush this because I feel like with data quality you kind of, you need to be like a little fresh.
[795.0s] **Shaan Ahuja**: Yeah.
[795.9s] **Andrew Foong**: Cognition wise.
[797.5s] **Andrew Foong**: And so like I'm okay to like, like let's, let's keep a steady pace, but we're not sprinting and burning out all of our energy because there's.
[811.1s] **Andrew Foong**: We're going to need it for the end of the race.
[813.0s] **Shaan Ahuja**: Yeah.
[813.4s] **Shaan Ahuja**: It's a, it's a marathon.
[814.5s] **Shaan Ahuja**: Um, but yes.
[816.4s] **Shaan Ahuja**: Heard on getting all the questions to Ryan and Bob up front.
[819.4s] **Andrew Foong**: Yeah.
[819.8s] **Shaan Ahuja**: I'll send you a list of that right after and then we can, we can tag team that together.
[824.9s] **Shaan Ahuja**: SMA and Andrew.
[827.0s] **Shaan Ahuja**: It's mostly going to be like getting a backfill of all the prices from Stripe, all the products from ship.
[833.0s] **Shaan Ahuja**: It's like products variants from ship, which I believe we have the price.
[837.4s] **Andrew Foong**: Okay.
[838.5s] **Andrew Foong**: Don't we have all this information?
[839.5s] **Andrew Foong**: Like we just export it from the Snowflake?
[842.6s] **Sma Chu**: Yeah.
[843.5s] **Sma Chu**: Wait.
[843.9s] **Sma Chu**: Yeah.
[844.1s] **Sma Chu**: What are you missing?
[845.3s] **Shaan Ahuja**: I'm missing everything from Stripe.
[847.8s] **Shaan Ahuja**: So priceless products, variants from Stripe.
[852.7s] **Shaan Ahuja**: Yeah.
[853.8s] **Andrew Foong**: Okay.
[854.2s] **Andrew Foong**: Small can get you that pretty quickly, right?
[856.2s] **Sma Chu**: Doing it right now.
[857.2s] **Shaan Ahuja**: Yeah.
[857.6s] **Andrew Foong**: Nice.
[857.8s] **Sma Chu**: And then the identification, you need Stripe side, not.
[863.1s] **Shaan Ahuja**: I need Stripe side now.
[864.9s] **Sma Chu**: Yeah.
[865.4s] **Sma Chu**: Okay.
[868.1s] **Shaan Ahuja**: And just a full, A full dump.
[870.4s] **Shaan Ahuja**: Not with the actives filtered out.
[873.2s] **Andrew Foong**: Okay.
[873.7s] **Andrew Foong**: And then so once you have all that.
[875.2s] **Sma Chu**: Yeah, I'm going to filter any dumps for whatever it's worth.
[877.0s] **Sma Chu**: Are you.
[877.2s] **Sma Chu**: Sorry, are you saying that.
[879.1s] **Sma Chu**: Are you saying that because you've seen that there's filtering.
[883.0s] **Shaan Ahuja**: I thought the, the export that we did from Stripe yesterday compared active stripe skis versus.
[890.6s] **Sma Chu**: Oh, yes, yes.
[891.4s] **Sma Chu**: Okay.
[891.6s] **Sma Chu**: But the ship stuff that I'm sending you has just been full dumps, correct?
[895.1s] **Shaan Ahuja**: Yeah.
[895.9s] **Sma Chu**: Okay, that's great.
[898.0s] **Sma Chu**: I just added the price table.
[899.2s] **Sma Chu**: What else do you need?
[902.5s] **Shaan Ahuja**: The.
[904.2s] **Shaan Ahuja**: From.
[904.5s] **Shaan Ahuja**: You added the ship's price data.
[907.8s] **Sma Chu**: Stripe data.
[909.0s] **Sma Chu**: Oh, Stripe.
[910.7s] **Shaan Ahuja**: Could you also do the stripe variant and product export?
[914.6s] **Sma Chu**: Yes.
[918.5s] **Andrew Foong**: Okay, so John, you're going to rattle the rest of the cleanup today.
[924.2s] **Andrew Foong**: Um, and then the other thing we need to do is get Bob and Ryan to test with you.
[937.3s] **Andrew Foong**: So once you're done with the cleanup, maybe schedule some time then for the testing.
[943.2s] **Shaan Ahuja**: Yeah, I'll try.
[944.6s] **Andrew Foong**: And that's tomorrow.
[946.5s] **Shaan Ahuja**: Yeah, let's.
[947.1s] **Shaan Ahuja**: Let's plan it for tomorrow so I can do some testing in my head before.
[950.9s] **Andrew Foong**: Okay, cool.
[952.3s] **Andrew Foong**: And then we, we can, we can test tomorrow and then we can fix any issues that we have post test and then we can hold the go, like hold the switch over the prod cover to Monday because I definitely don't want to do it on a Friday.
[967.9s] **Shaan Ahuja**: Yeah.
[969.0s] **Andrew Foong**: But then like, even if, like I think a Friday to Monday, like, I don't know, timeline update is that's okay.
[977.5s] **Andrew Foong**: As long as we're good to go right in.
[979.4s] **Shaan Ahuja**: Yep, I agree.
[981.0s] **Andrew Foong**: Cool.
[981.7s] **Andrew Foong**: And sm, how's your data piece?
[988.4s] **Sma Chu**: Yeah, I'm just working my way through product by product.
[990.5s] **Sma Chu**: I think I'm on base right now.
[994.4s] **Sma Chu**: No, I think I'm done.
[995.1s] **Sma Chu**: I think I'm good with base.
[996.0s] **Sma Chu**: I just need to double check that some of the missing stuff is good.
[998.8s] **Sma Chu**: But like all of the, all the SKUs that I had previously that were that we've properly maths back to the product lines.
[1009.8s] **Sma Chu**: I think the cost amounts are more accurate than what I had before.
[1017.6s] **Sma Chu**: So I'm gonna go through blanket and pillow, and then that should largely get me through to being able to do everything there.
[1029.8s] **Sma Chu**: Cool.
[1032.1s] **Andrew Foong**: That's actually a good sign because usually when somebody doing financial reporting tells me that the new way is more accurate, it means you're about 75 to 80% of the way there.
[1046.9s] **Shaan Ahuja**: And now I just have to make it faster and more detailed.
[1051.3s] **Sma Chu**: Yes.
[1051.9s] **Andrew Foong**: Yeah.
[1052.4s] **Andrew Foong**: Oh, and splash.
[1053.5s] **Andrew Foong**: Finished the rest of the validation, but.
[1058.0s] **Shaan Ahuja**: Cool.
[1059.6s] **Andrew Foong**: Cool.
[1060.1s] **Andrew Foong**: Okay.
[1060.7s] **Andrew Foong**: Sounds like a plan.
[1062.3s] **Andrew Foong**: Sean, I think I like how you're keeping us updated as.
[1065.5s] **Andrew Foong**: As things get completed, so please keep doing that.
[1070.1s] **Shaan Ahuja**: All right, stay tuned for a SKU report in the next, you know, two hours, and then I'll move on to components, and then I'll do the same thing for demand SKUs.
[1080.0s] **Andrew Foong**: Cool.
[1080.8s] **Andrew Foong**: Great stuff.
[1081.5s] **Andrew Foong**: Everybody.
[1082.1s] **Andrew Foong**: Coffee up.
[1082.8s] **Andrew Foong**: And remember, marathon, not a sprint.
[1086.6s] **Shaan Ahuja**: Exactly.
[1088.3s] **Shaan Ahuja**: All right.
[1088.8s] **Shaan Ahuja**: Or maybe it's a.
[1090.3s] **Shaan Ahuja**: It's like an 800 meter dash for this week.
[1093.2s] **Andrew Foong**: Oh, I hate the 800.
[1095.4s] **Shaan Ahuja**: It's hard.
[1096.0s] **Shaan Ahuja**: It's brutal.
[1097.1s] **Andrew Foong**: They used to make me run that in high school before I became a jumper.
[1102.2s] **Shaan Ahuja**: Oh, you were.
[1103.0s] **Shaan Ahuja**: Were you a high jumper or long jumper?
[1105.3s] **Andrew Foong**: Long jumper.
[1106.4s] **Shaan Ahuja**: Okay.
[1106.7s] **Andrew Foong**: Not very good, though.
[1108.4s] **Shaan Ahuja**: That's all right.
[1109.6s] **Shaan Ahuja**: You should probably be me.
[1111.2s] **Andrew Foong**: I'm built like an ostrich, large and flightless.
[1114.7s] **Shaan Ahuja**: You have wings.
[1115.4s] **Shaan Ahuja**: It'll get you a couple more feet.
[1119.3s] **Shaan Ahuja**: All right, chugging along, and then I'll see you shortly for that phase two call.
[1126.5s] **Andrew Foong**: Cool, thanks.
[1127.4s] **Sma Chu**: All right.
[1128.3s] **Sma Chu**: Actually, I mean.
[1129.2s] **Andrew Foong**: Sean.
[1130.5s] **Andrew Foong**: No, nevermind.
[1131.2s] **Andrew Foong**: I'll see you there.
[1132.9s] **Sma Chu**: Okay.
[1133.6s] **Shaan Ahuja**: All right, let's see.
[1135.2s] **Sma Chu**: Bye.
