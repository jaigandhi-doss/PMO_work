# Eight Sleep Launch — Product Hierarchy, SKU Mapping, and Stripe/Ship Alignment

_Date: 2025-10-23T22:10:00.000Z_

## Speakers
- Bob Kinney (id: 0)
- SF Silverstone (id: 1)
- SF Silverstone (id: 2)
- Ryan Stanley (id: 3)

## Transcript

[233.7s] **Bob Kinney**: Can you hear me?
[234.1s] **Bob Kinney**: Okay.
[255.4s] **SF Silverstone**: Hello?
[257.8s] **SF Silverstone**: Hello.
[258.3s] **SF Silverstone**: Can you hear us?
[259.9s] **Bob Kinney**: We can hear you.
[263.1s] **SF Silverstone**: Cool, Cool.
[264.2s] **SF Silverstone**: All right.
[266.0s] **SF Silverstone**: Are we waiting for Ryan too?
[269.2s] **SF Silverstone**: Maybe.
[269.6s] **SF Silverstone**: We probably get started and Ryan will.
[271.2s] **SF Silverstone**: Oh, Ryan did accept.
[273.5s] **SF Silverstone**: Okay.
[275.9s] **SF Silverstone**: If you think he needs all the time, we should get started.
[279.8s] **SF Silverstone**: Yeah, let's go ahead and get started.
[282.0s] **SF Silverstone**: So I want to show you some updates from last time.
[289.3s] **SF Silverstone**: Hey, Ryan.
[290.8s] **SF Silverstone**: All right, so the two, I think the two big changes we needed to make in order for us to be ready for even considering production is the hierarchy level between products and variants.
[304.1s] **SF Silverstone**: Which when we did our, when we had our meeting last week, we were sending everything to Stripe and Medusa at the same level.
[312.9s] **SF Silverstone**: So there was no like product variant hierarchy.
[315.6s] **SF Silverstone**: So we went back and we changed that.
[318.8s] **SF Silverstone**: And then we also are adding, we added logic.
[321.8s] **SF Silverstone**: So our demand SKUs are linked to regional variants and that means anytime Bob, you know, Jackie comes out with the new hardware version that will flow automatically to ship.
[335.9s] **SF Silverstone**: So goal of today is just to show you kind of the current functionality, prove that it works, and then discuss the sequence of steps we need to accomplish to get or to switch over from staging to prod.
[348.5s] **SF Silverstone**: And I imagine there's some test cases we want to go through internally before we make a big change like that.
[355.0s] **SF Silverstone**: So first I'll start with Medusa.
[357.4s] **SF Silverstone**: So in our demand SKU table, now there is a new sub table for demand side products.
[368.3s] **SF Silverstone**: And of course we need to go and backfill all this with the correct, correct products here.
[374.7s] **SF Silverstone**: But this is, this would be like your pod 5, pod 4, etc.
[378.7s] **SF Silverstone**: And these we've actually already created in ship.
[381.8s] **SF Silverstone**: I don't have login credentials to ship directly, but you know, you should see this in there.
[389.6s] **SF Silverstone**: And additionally, and actually do you mind checking that right now, Ryan or Bob just want to make sure this is showing at the correct hierarchy level.
[404.8s] **Ryan Stanley**: Yeah, I was just checking.
[405.8s] **Ryan Stanley**: I was going to check too.
[412.0s] **SF Silverstone**: And then you can pick one Ryan, and we'll go ahead and create a product variant.
[416.9s] **SF Silverstone**: And you should see that populate live at the correct hierarchy level.
[422.6s] **Ryan Stanley**: Bob might get there faster than me.
[424.2s] **Ryan Stanley**: I'm trying to get my password.
[427.8s] **Bob Kinney**: Where is the, what are the names of these things?
[430.8s] **SF Silverstone**: The name should be Pod5.
[432.2s] **SF Silverstone**: Test is one of the three that we have.
[436.7s] **Ryan Stanley**: Oh yeah, I see.
[437.9s] **Bob Kinney**: Yeah, I see it.
[438.6s] **Bob Kinney**: Yep.
[439.2s] **SF Silverstone**: Okay, cool.
[441.0s] **SF Silverstone**: So you should see some demand or some variance under that.
[446.2s] **SF Silverstone**: SKU should be like base four.
[450.2s] **SF Silverstone**: Do you see those?
[451.4s] **Bob Kinney**: Yep.
[452.3s] **Bob Kinney**: Okay, cool.
[453.6s] **SF Silverstone**: So how this works is anytime that your team needs to make a new product, there's going to be a form and I imagine we're only adding to this like one once or twice a year.
[467.0s] **SF Silverstone**: That creates a.
[468.5s] **SF Silverstone**: On this table, we store the ship product id and then anytime that a demand SKU is created, and this pertains to like the regional variance, the size breaks for a specific sku, we will send that information to ship as well.
[487.3s] **SF Silverstone**: So If I specify pod 5 and then sync this over, you will see that reflect in ship.
[497.8s] **SF Silverstone**: And of course this all happens like this is going to happen behind the scenes.
[502.4s] **SF Silverstone**: This isn't something that you're going to have to manually click Every time when you submit the form to create a new demand sku, it will go and click that button and send information to ship.
[520.4s] **Bob Kinney**: So I, I should have seen a, a new variant show up.
[523.8s] **Bob Kinney**: Is that what, is that what I'm expecting?
[526.9s] **SF Silverstone**: Yes, but I think something.
[529.7s] **SF Silverstone**: Oh, there we go.
[534.6s] **Ryan Stanley**: Because I didn't.
[535.2s] **Ryan Stanley**: Yeah, I didn't see anything under POD five test show up.
[538.0s] **Ryan Stanley**: I had.
[538.9s] **SF Silverstone**: You should have just seen one.
[540.6s] **Ryan Stanley**: Now I just.
[541.1s] **Ryan Stanley**: Now I see.
[542.2s] **Ryan Stanley**: Yeah, I see one more.
[543.0s] **Ryan Stanley**: I see one that was added now.
[544.5s] **SF Silverstone**: Yeah, it should be a base for acc.
[550.2s] **SF Silverstone**: Okay, so what you'll, what you'll notice here is we have a lot of cleaning to do in terms of mapping the regional variants to demand SKUs.
[560.2s] **SF Silverstone**: But you'll notice now that instead of having to map out every single supply side skew, how this is going to work is anytime that there's a new like SKU added to region variant, we're going to go and update our SKU mapping.
[577.0s] **SF Silverstone**: There's a little bit of like a hiccup that I had with the SKU mapping API, something about like this ID being required and we can resolve that if we have time today.
[588.0s] **SF Silverstone**: But the TLDR is you no longer will have to manage this like giant array of link supply side SKUs.
[596.7s] **SF Silverstone**: It's all going to be auto populated from regional variants.
[599.6s] **SF Silverstone**: And this is what we talked about last discussion, Bob.
[602.7s] **Bob Kinney**: Yep.
[603.7s] **SF Silverstone**: Okay, cool.
[604.7s] **SF Silverstone**: So now let's look at Stripe.
[608.0s] **SF Silverstone**: So for Stripe, same exact flow, we have our demand side products and this is the product.
[619.2s] **SF Silverstone**: Yeah, the product level and stripe and then our variants or demand skews, those will sit as prices.
[627.3s] **SF Silverstone**: So in Stripe and I will share this test environment that we set up with Andrew.
[641.8s] **SF Silverstone**: All right, so I'm in this test environment that we set up together.
[646.8s] **SF Silverstone**: So here is a.
[652.6s] **SF Silverstone**: There is a POD for test.
[655.0s] **SF Silverstone**: So make sure that this is the correct one.
[662.0s] **SF Silverstone**: Yeah, I noticed that there's like no validation for stripe.
[665.2s] **SF Silverstone**: So you can just create an infinite amount of POD fours If you want.
[670.1s] **Ryan Stanley**: Yeah.
[673.8s] **SF Silverstone**: I'm actually just going to swap this out.
[675.8s] **SF Silverstone**: Oh no, that's, that was the wrong one.
[685.7s] **SF Silverstone**: Okay, that's, that's fine.
[687.4s] **SF Silverstone**: This is, this is the correct one.
[688.8s] **SF Silverstone**: They line up.
[690.4s] **SF Silverstone**: So I'm going to create a new price linked to the pod 4 and we should see that populate here.
[700.5s] **SF Silverstone**: So I'm on my demand skus.
[703.8s] **SF Silverstone**: I will link a demand SKU to POD for test.
[714.0s] **SF Silverstone**: Again these will be auto populated.
[716.0s] **SF Silverstone**: It's not like you're going to have to manually check these.
[718.8s] **SF Silverstone**: This is just for testing the integration.
[727.9s] **SF Silverstone**: And this will create a new price in stripe.
[733.8s] **SF Silverstone**: Actually key question here.
[735.6s] **SF Silverstone**: So these, when we're entering prices these are the prices that will show up on the actual site.
[740.6s] **SF Silverstone**: So it's, it's very crucial that these are correct.
[744.7s] **SF Silverstone**: Do you have different prices per product here?
[749.5s] **SF Silverstone**: Per like base acc?
[753.4s] **SF Silverstone**: I imagine.
[754.2s] **SF Silverstone**: Yes.
[757.1s] **Ryan Stanley**: Yeah, yeah we have different.
[758.3s] **Ryan Stanley**: You mean when you say prices you mean like dollar, like dollar amounts, like currency amount or do you mean, do you mean price in the, in the stripe sense as like a variant?
[769.0s] **SF Silverstone**: I mean I, I know we typically have one like true variant but we'll have different prices for that variant.
[775.8s] **SF Silverstone**: Right.
[777.6s] **Ryan Stanley**: So this is a product here you're looking at POD Fortest is the product and then the variance are what are called the prices.
[783.7s] **Ryan Stanley**: Like so you'd have like.
[785.0s] **Ryan Stanley**: And we have them based on.
[786.3s] **Ryan Stanley**: Yeah, and they, they've different SKUs.
[789.8s] **Ryan Stanley**: Yeah, demand SKUs.
[790.9s] **Ryan Stanley**: So yeah there'd be multiple.
[793.2s] **Ryan Stanley**: We'd have one for example that takes the euro as the main currency for example and it's for, it's for our European and it would be priced in euro.
[804.2s] **Ryan Stanley**: Right.
[806.3s] **Ryan Stanley**: Same thing for you know, Saudi Arabia.
[811.0s] **Ryan Stanley**: We'd have a different currency.
[813.4s] **Bob Kinney**: Yeah.
[813.8s] **Bob Kinney**: So the, the differentiation to make here is, is that like.
[816.7s] **Bob Kinney**: And I also have a follow up question because like it looks like the variant got created in ship Medusa with some starting price but like the prices like eventually need to be accurate in should Medusa as well.
[834.4s] **SF Silverstone**: Of course.
[835.0s] **SF Silverstone**: Yeah.
[837.3s] **Bob Kinney**: So the problem, the problem is is that right now and we have unfortunately a mixture of this across stripe but the, some sometimes the product will have multiple prices or price in stripe and sometimes it'll have a single price.
[865.6s] **Bob Kinney**: But like ultimately like that's going to map back to a price that's on the variant in ship Medusa.
[875.8s] **Bob Kinney**: So the models don't quite overlap.
[878.0s] **Bob Kinney**: 100.
[878.7s] **Bob Kinney**: That is the problem.
[880.0s] **Bob Kinney**: But so any stripe price that shares the same metadata SKU on the price object, it's intended to be part of the same variant.
[898.0s] **Bob Kinney**: In Ship Medusa.
[900.3s] **SF Silverstone**: Yeah.
[901.8s] **SF Silverstone**: And it sounds like in ship Medusa, is it a one to one relationship between variants and prices or is it also one to many?
[910.7s] **Bob Kinney**: So you can have multiple prices in different currencies, but you can't have multiple prices in the same currency.
[918.0s] **Bob Kinney**: So right now the way that the we have to do it in Stripe to support free replacements and paid replacements is that we actually have to have two prices.
[933.0s] **SF Silverstone**: Yep, I remember that.
[934.1s] **Bob Kinney**: Stripe.
[935.1s] **SF Silverstone**: Yeah.
[935.8s] **Bob Kinney**: But in ship Medusa, basically we always want to have the one that is paid.
[941.8s] **Bob Kinney**: And then we, if we do free replacements, we do that as like a modification on the OR line item where we basically say that it's a 100% discount.
[955.6s] **Bob Kinney**: Okay.
[956.4s] **SF Silverstone**: So does that make sense?
[957.4s] **SF Silverstone**: So we'll have to store.
[959.2s] **Bob Kinney**: We.
[959.6s] **SF Silverstone**: We knew that we would store a price object in dos.
[963.6s] **SF Silverstone**: It, it sounds like it's going to be like the machinery to keep these two.
[968.1s] **SF Silverstone**: To keep Medusa and Stripe in sync.
[970.4s] **SF Silverstone**: It's not our job to continue to update these sources, but as long as we write the correct price from the beginning.
[979.0s] **SF Silverstone**: I just, I just want to frame DOS correctly in my mind as we are not the brain that is telling both of these systems how to talk to each other.
[987.1s] **SF Silverstone**: We are writing to.
[989.0s] **Bob Kinney**: Because you're doing the project, they don't talk to each other.
[992.9s] **Bob Kinney**: That's the thing.
[994.2s] **Bob Kinney**: And that's kind of one of the many disconnects we have right now.
[998.8s] **SF Silverstone**: Okay, cool.
[1000.6s] **SF Silverstone**: Yeah.
[1001.0s] **SF Silverstone**: I'm trying to understand the MVP that we need to get this live for you and valuable until you ultimately do switch to.
[1011.3s] **SF Silverstone**: We are only writing information to Ship and then ship is writing to Stripe.
[1016.1s] **SF Silverstone**: Right.
[1016.6s] **SF Silverstone**: So we wouldn't even.
[1019.6s] **Bob Kinney**: The end result is that the product catalog that exists in Stripe goes away.
[1023.7s] **Bob Kinney**: Like that's the end.
[1024.6s] **Bob Kinney**: The, the end goal is, is that the, the that Stripe doesn't have any concept of prices or anything.
[1031.3s] **Bob Kinney**: Like it just doesn't have.
[1032.6s] **SF Silverstone**: The only thing knows Stripe exists except for the engineers.
[1035.5s] **SF Silverstone**: Yes.
[1036.2s] **Bob Kinney**: Like at that point, the only thing that Stripe is doing is literally doing like the payment, the actual payment where it's like ship is sending a set a request to say bill this customer with this credit card.
[1047.8s] **Bob Kinney**: This amount.
[1049.3s] **SF Silverstone**: Yeah.
[1049.5s] **SF Silverstone**: Just does what it's made for.
[1051.6s] **Bob Kinney**: Exactly.
[1052.4s] **SF Silverstone**: Yeah.
[1053.3s] **Bob Kinney**: We've been trying.
[1054.7s] **Bob Kinney**: We've been abusing it for things that it's not well built for.
[1057.8s] **SF Silverstone**: Yeah.
[1059.2s] **SF Silverstone**: Okay.
[1060.0s] **SF Silverstone**: It seems that the biggest gap, if I, if I'm just going to articulate what's kind of missing here, we need to have prices that are created upon demand side skew like entering A new demand side skew populate to both ship and stripe.
[1078.5s] **SF Silverstone**: In Stripe we will have the two prices.
[1081.4s] **SF Silverstone**: The one that we actually entered and then the $0 price.
[1086.2s] **SF Silverstone**: I think that's missing before we go to prod.
[1090.0s] **SF Silverstone**: And then fixing the mapping with.
[1096.8s] **SF Silverstone**: Or fixing the API issue with SKU mapping.
[1100.2s] **SF Silverstone**: We haven't been able to have a successful write yet so we can.
[1105.8s] **Bob Kinney**: Is that still failing that.
[1108.0s] **Bob Kinney**: That should have the.
[1108.9s] **Bob Kinney**: The required ID should be resolved like that should have been resolved already.
[1112.8s] **SF Silverstone**: Yeah, I. I remember us discussing it in Slack.
[1116.2s] **SF Silverstone**: It's.
[1117.3s] **SF Silverstone**: I'm still facing an issue with it.
[1118.8s] **SF Silverstone**: I can actually show you the error message I'm getting live.
[1122.3s] **SF Silverstone**: That would help a lot actually.
[1126.8s] **SF Silverstone**: So I'm going to send an array.
[1129.2s] **SF Silverstone**: So here's the bundle components I'm going to include.
[1131.8s] **Bob Kinney**: Actually no, I.
[1133.3s] **Bob Kinney**: This.
[1134.3s] **Bob Kinney**: I'm literally fixing this problem right now.
[1138.8s] **SF Silverstone**: Oh, okay.
[1140.4s] **Bob Kinney**: There I discovered a problem with.
[1145.0s] **Bob Kinney**: With the validation and creation of bundle bundle mappings.
[1150.6s] **Bob Kinney**: So it's.
[1152.0s] **Bob Kinney**: I. I'm.
[1153.7s] **Bob Kinney**: I'm with you.
[1154.4s] **Bob Kinney**: And like I was literally right before this call working on.
[1156.9s] **Bob Kinney**: On a fixed.
[1158.1s] **SF Silverstone**: Okay.
[1158.4s] **SF Silverstone**: Okay, cool.
[1160.0s] **SF Silverstone**: Relieving to know that it.
[1161.4s] **SF Silverstone**: That isn't on us then it's not.
[1163.9s] **Bob Kinney**: It's not you.
[1164.6s] **Bob Kinney**: It's not you.
[1166.1s] **SF Silverstone**: Is.
[1166.5s] **SF Silverstone**: Is it the sku.
[1167.4s] **SF Silverstone**: Is it the skew being.
[1170.6s] **SF Silverstone**: You know, it's.
[1171.4s] **SF Silverstone**: There's an error validation saying that it's null when it isn't null.
[1175.8s] **Bob Kinney**: It's basically the.
[1177.3s] **Bob Kinney**: The issue is.
[1178.1s] **Bob Kinney**: Is that the.
[1178.9s] **Bob Kinney**: The.
[1179.3s] **Bob Kinney**: When we.
[1180.2s] **Bob Kinney**: So when we create a mapping in ship, we validate that all of the targets are in fact are like already exist.
[1189.6s] **Bob Kinney**: So like the.
[1190.7s] **Bob Kinney**: Either the inventory item exists or the another mapping exists.
[1194.9s] **Bob Kinney**: And the part that is intending to validate bundle mappings doesn't correctly detect that it's a bundle mapping.
[1203.1s] **SF Silverstone**: Got it.
[1203.7s] **SF Silverstone**: Okay, cool.
[1204.6s] **SF Silverstone**: That makes sense.
[1207.0s] **SF Silverstone**: Look, I know that I don't want to take up too much of your time and you know, this clearly isn't.
[1212.7s] **Ryan Stanley**: We are.
[1213.2s] **SF Silverstone**: We aren't ready ready to switch over.
[1215.3s] **SF Silverstone**: But here's what I'll do.
[1216.6s] **SF Silverstone**: I'm going to put together some test cases that you know, we can all have and then I'll work on the price coordination and let's just sync early next week and then I, I want to make sure that we can get this out for you guys as soon as possible because I know it's.
[1229.7s] **Bob Kinney**: Yeah, it's going to help a lot.
[1231.3s] **Bob Kinney**: My.
[1232.0s] **Bob Kinney**: My biggest ask that I don't think we've covered yet is like what happens if somebody modifies a mapping in ship because it'll happen and then DOS comes and blows that away.
[1252.2s] **SF Silverstone**: Yes, I agree.
[1253.5s] **SF Silverstone**: I'll try to outline everything in the test cases, Bob, and all the scenario planning and we can get hyper specific about how we want to handle every edge case.
[1262.7s] **Ryan Stanley**: Okay.
[1263.3s] **Bob Kinney**: Yeah, that's the biggest one that I want to make sure is addressed before.
[1267.0s] **Bob Kinney**: Before I sign up, before I sign off on.
[1271.1s] **SF Silverstone**: Of course, you guys for that, Bob, do you just want us to come with a couple proposals and options of how we might handle that?
[1279.0s] **Bob Kinney**: My personal preference, and I'm open to discussion, but my personal preference would be is that like it that if There are additional SKUs that are on the existing mapping that they don't get wiped out.
[1296.2s] **Bob Kinney**: That basically DOS always takes it from the standpoint of like it will always add skews, but it will never remove SKUs.
[1303.4s] **SF Silverstone**: So it's like a.
[1304.3s] **SF Silverstone**: If we try to add something it's a bi directional sync.
[1307.3s] **Bob Kinney**: But let's say that somebody had a. I wouldn't say.
[1309.7s] **Bob Kinney**: I wouldn't.
[1310.4s] **Bob Kinney**: I wouldn't say it's a bi directional sink.
[1312.4s] **Bob Kinney**: Think about it as like you DOS generates what it thinks the mapping should be and it gets a copy of what exists in ship and then does a union of the two.
[1327.0s] **SF Silverstone**: Yeah, okay.
[1327.7s] **SF Silverstone**: It's append only.
[1328.9s] **SF Silverstone**: Cool.
[1329.5s] **SF Silverstone**: It's append only.
[1330.4s] **SF Silverstone**: But then the union will get synced back to dos.
[1334.1s] **SF Silverstone**: So DOS has the mappings as well.
[1335.6s] **SF Silverstone**: Right.
[1336.4s] **SF Silverstone**: Because I'm just worried that if we don't have that data on the DOS side once this mod does his reporting that we might be missing some bundles.
[1343.6s] **SF Silverstone**: Got it.
[1345.0s] **SF Silverstone**: Yeah.
[1345.5s] **Bob Kinney**: I mean, sure.
[1348.3s] **Bob Kinney**: The problem is is that like there's always going to be the case that like things are going to get overridden.
[1352.8s] **Bob Kinney**: So like on a, on a per order basis.
[1356.2s] **Bob Kinney**: So like the mappings are like trusting that this is going to be the source of truth of every order is not.
[1363.7s] **Bob Kinney**: Is is already a falsehood.
[1369.4s] **SF Silverstone**: It's a falsehood if there's no validation for order like line item or order.
[1376.0s] **Bob Kinney**: I mean like there are specific cases where ops will say fulfill this with an alternative sku.
[1382.5s] **Bob Kinney**: Yeah, like, like as an example I, you know the, the customer needs a cover replacement but we don't have any split bundles.
[1394.2s] **Bob Kinney**: This is a little bit of a contrived example because hopefully we're getting away from this modeling of shipping everything.
[1400.4s] **Bob Kinney**: But what exists today is that the hub and cover bundles in most regions are a single item that's put into a 3pls inventory.
[1413.0s] **Bob Kinney**: If there isn't an individual cover to ship for a replacement Oftentimes Nick or Levon will just tell me, ship the customer a bundle.
[1425.9s] **Bob Kinney**: So even filled that item with something that will never.
[1430.3s] **Bob Kinney**: We will never want to exist in the DOS mappings.
[1435.1s] **SF Silverstone**: Got it?
[1435.7s] **SF Silverstone**: Yeah.
[1436.1s] **SF Silverstone**: What we, what we've done on the supply side is we'll have an alias table where even if something isn't a true SKU and it's a typo or if it's an alteration, we can have that in dos.
[1447.2s] **SF Silverstone**: But yeah, we'll, we'll get to the bottom of like all these edge cases.
[1450.8s] **Bob Kinney**: And I'm just, I'm just trying to make sure that like, we're, we're.
[1454.9s] **Bob Kinney**: We're aligned on like what DOS is going to be used for on the reporting side, which is like identifying what the ultimate items are.
[1462.2s] **Bob Kinney**: It should not be looking at it as a state from a standpoint of like, oh, like I'm going to trace down that this order was for this skew and for that, like this demand side skew.
[1474.1s] **Bob Kinney**: And these are the only things that could be fulfilled.
[1477.1s] **Bob Kinney**: Like that is.
[1478.0s] **Bob Kinney**: That is already in ship.
[1479.1s] **Bob Kinney**: Ship is, is telling you that like, for this order, these items were used to fulfill.
[1487.0s] **Bob Kinney**: DOS is not responsible for that.
[1489.7s] **Bob Kinney**: I just want to make sure that we're clear on the value providing here.
[1494.7s] **SF Silverstone**: Okay, got it.
[1496.6s] **SF Silverstone**: So if Ship tells us that, then Smosh be able to get that.
[1499.8s] **SF Silverstone**: As long as we know like the.
[1501.4s] **Bob Kinney**: SKUs what DOS is offering is like what the SKUS that ship fulfilled, what those are and what they cost.
[1510.2s] **Bob Kinney**: Like, that's what DOS is providing.
[1513.2s] **Bob Kinney**: But like ship is telling you that for this order, for this line item, Ship, we shipped these SKUs.
[1522.3s] **SF Silverstone**: Yes, perfect.
[1523.5s] **SF Silverstone**: We are aligned.
[1525.1s] **SF Silverstone**: Ship is the master source of truth for transactional data.
[1528.1s] **SF Silverstone**: Right now all the transactions happen in.
[1530.0s] **SF Silverstone**: Ship, but like anything about a specific.
[1532.2s] **SF Silverstone**: SKU, the master data lives in DOS.
[1534.2s] **SF Silverstone**: Master data.
[1534.7s] **Bob Kinney**: Master data lives in DOS, like 100% aligned.
[1537.3s] **Bob Kinney**: Again, I just want to make sure that's so that's why this should not be a two way map.
[1542.6s] **SF Silverstone**: Yeah, that makes sense to us, Bob.
[1546.5s] **SF Silverstone**: Cool.
[1547.5s] **SF Silverstone**: All right, thanks for the time.
[1548.6s] **SF Silverstone**: We have to jump to another call quickly, but I'll follow up with Slack action items and we'll get something else scheduled.
[1555.1s] **SF Silverstone**: Cool.
[1557.1s] **SF Silverstone**: Thank you all so much as.
[1558.8s] **Bob Kinney**: See you.
[1559.1s] **Ryan Stanley**: Thank you.
[1559.8s] **SF Silverstone**: Bye.
[1564.0s] **SF Silverstone**: Right.
