# Eight Sleep System Architecture Review

_Date: 2025-08-14T22:00:00.000Z_

## Speakers
- Luke Whiteman (id: 0)
- Andrew Foong (id: 1)

## Transcript

[25.7s] **Luke Whiteman**: It.
[58.7s] **Andrew Foong**: This meeting is being recorded.
[323.6s] **Luke Whiteman**: Andrew.
[324.4s] **Andrew Foong**: Mr. Luke, how are you?
[326.2s] **Luke Whiteman**: Good, how are you?
[328.4s] **Andrew Foong**: Not too bad.
[333.1s] **Andrew Foong**: Yeah.
[333.2s] **Andrew Foong**: I wanted to catch up with you on a few things because I think the more real time we have the conversation, just the.
[344.7s] **Andrew Foong**: The better things will go.
[345.8s] **Andrew Foong**: And if you have things for me to please don't hesitate.
[351.6s] **Andrew Foong**: So I had a couple observations after thinking through this a little and I think there's a couple things that might be helpful for us to align on and.
[361.6s] **Andrew Foong**: Or add.
[362.0s] **Andrew Foong**: And I know this is the first draft, so I'm not expecting like perfection, but I think these things will need to be addressed at some point.
[372.2s] **Andrew Foong**: So I guess number one is like a question.
[375.1s] **Andrew Foong**: Are you.
[375.7s] **Andrew Foong**: Is this.
[376.3s] **Andrew Foong**: Is this figma a design of the process or the system or both?
[385.4s] **Luke Whiteman**: The process for implementation or the process for operating the system within eight sleep?
[390.4s] **Andrew Foong**: Oh, see, that's also a good question.
[391.6s] **Andrew Foong**: I. I don't know like it is.
[395.8s] **Luke Whiteman**: It is an articulation of the system and a partial articulation, a very high level articulation of the process within eight sleep.
[405.6s] **Andrew Foong**: Okay.
[406.0s] **Luke Whiteman**: It is not an articulation of the implementation, however it can be used, can be augmented to show kind of like here's the phasing of implementation.
[418.0s] **Luke Whiteman**: But no, a different type of diagram is usually used to articulate the implementation processes.
[425.0s] **Andrew Foong**: Okay, got it, got it, got it.
[430.1s] **Luke Whiteman**: Okay.
[431.0s] **Andrew Foong**: And then it seems like this is also a map like what we would like the final process to be.
[438.1s] **Luke Whiteman**: Right?
[439.7s] **Luke Whiteman**: Yes.
[439.9s] **Luke Whiteman**: This is an expression of how DOS DOS would fit into and assist you in operating your processes.
[447.4s] **Luke Whiteman**: Okay.
[447.8s] **Luke Whiteman**: I think good thing to call out is like this is the moment now to be like, hey, like we actually would love to do things this way.
[454.6s] **Luke Whiteman**: Like okay, cool.
[455.4s] **Luke Whiteman**: Now we have this baseline.
[456.6s] **Luke Whiteman**: Let's iterate this to reflect that change.
[458.8s] **Luke Whiteman**: Sometimes customers are like, we don't change anything.
[460.7s] **Luke Whiteman**: Can we just do it the way that we are doing it now, but instead robust system and then augment from there.
[466.9s] **Luke Whiteman**: Neither are possible.
[468.3s] **Andrew Foong**: Okay, cool.
[473.9s] **Andrew Foong**: Okay.
[475.5s] **Andrew Foong**: I think like one thing that we'll need to get to and maybe this is like for a future conversation or this is like the next step.
[485.9s] **Andrew Foong**: But if this is just the process design, I think it's maybe missing two things.
[493.3s] **Luke Whiteman**: Okay.
[494.2s] **Andrew Foong**: One is what does the system architecture look like?
[498.7s] **Andrew Foong**: And it's kind of here with like API endpoints or like you know, slash, create, demand, skew, things like that.
[507.6s] **Andrew Foong**: But I think like we should probably have the system design as well.
[512.6s] **Andrew Foong**: Otherwise we will.
[515.0s] **Luke Whiteman**: Tell me a little bit what you mean by system design.
[518.2s] **Luke Whiteman**: Yeah, just describe to me that like your, your Definition of that.
[522.1s] **Andrew Foong**: Yeah.
[522.9s] **Andrew Foong**: So I, I guess, like, if I think about it, I like to think about things in entities.
[527.1s] **Luke Whiteman**: Right.
[527.4s] **Andrew Foong**: So there's a catalog.
[528.8s] **Andrew Foong**: We have the SKU lookup matrix.
[530.9s] **Luke Whiteman**: Yep.
[531.4s] **Andrew Foong**: Like, this is just like, it just lives in DOS master data.
[534.1s] **Andrew Foong**: But I would kind of expect, like, there's a entity called catalog that talks to.
[538.6s] **Andrew Foong**: We know it's going to talk to the purchase order system, it's going to talk to Ship.
[543.2s] **Andrew Foong**: Ship is going to talk to 3pls.
[544.8s] **Andrew Foong**: It's kind of like doing that ERD diagram at the system component level.
[549.9s] **Luke Whiteman**: Yeah, yeah, yeah.
[551.9s] **Andrew Foong**: Okay.
[552.4s] **Luke Whiteman**: And what level of fidelity?
[554.3s] **Luke Whiteman**: Because in some ways the diagram.
[556.0s] **Luke Whiteman**: And that's not a problem at all.
[557.1s] **Luke Whiteman**: I'm just trying to understand it.
[557.9s] **Luke Whiteman**: So we can go.
[558.3s] **Andrew Foong**: Yeah, of course.
[560.7s] **Luke Whiteman**: The diagram that's in there, like, that is an articulation of that to some degree.
[565.2s] **Luke Whiteman**: Right.
[565.4s] **Luke Whiteman**: Like you have, okay, the factory item master.
[567.8s] **Luke Whiteman**: Right.
[568.0s] **Luke Whiteman**: And to us, that's like, okay, that's expressed.
[569.9s] **Luke Whiteman**: That's expressive of an entity within DOS that is going to be relational to a bunch of other things.
[575.6s] **Luke Whiteman**: But if it's helpful, we can also map that out on, like, specifically, what does that mean?
[579.5s] **Luke Whiteman**: That is a table.
[580.7s] **Luke Whiteman**: That table has primary keys that are related to this table.
[583.4s] **Luke Whiteman**: Yeah.
[584.0s] **Luke Whiteman**: This is not a table.
[585.0s] **Luke Whiteman**: This is a workflow.
[586.3s] **Luke Whiteman**: Okay.
[586.8s] **Luke Whiteman**: This is a form.
[587.5s] **Luke Whiteman**: And we can express that a little bit more clearly.
[589.4s] **Luke Whiteman**: It's sort of abstracted in the way that it is in here.
[591.5s] **Andrew Foong**: Yeah.
[591.9s] **Andrew Foong**: And I kind of see that here.
[592.9s] **Andrew Foong**: Like, I think we're just missing an intermediate layer.
[596.5s] **Andrew Foong**: Like, I see, like, tables is like, very.
[602.1s] **Andrew Foong**: It's.
[602.5s] **Andrew Foong**: It's like low level.
[603.4s] **Andrew Foong**: Right.
[603.7s] **Andrew Foong**: And like, we need to nail the schema design.
[605.4s] **Andrew Foong**: The tables are super important, but it's almost like you've got a bunch of loose organelles floating around.
[610.8s] **Andrew Foong**: You need to put, like a cell around them.
[613.7s] **Andrew Foong**: So, like, I think some of these tables should live together in, like, system.
[618.8s] **Luke Whiteman**: Right.
[619.4s] **Andrew Foong**: And I feel like that's.
[620.5s] **Andrew Foong**: That's what I think of when I think of, like, system design.
[622.6s] **Luke Whiteman**: Okay.
[623.1s] **Andrew Foong**: Maybe at some point you're going to bring like an engineer and architect into this.
[626.1s] **Andrew Foong**: But I feel like that's where usually, like, an engineering, like, grouping of the.
[631.2s] **Andrew Foong**: The things that belong together goes together.
[633.2s] **Luke Whiteman**: Yeah, yeah, that makes sense.
[634.8s] **Luke Whiteman**: It's.
[635.2s] **Luke Whiteman**: It's a little different in dos because, okay, we're not like, building architecture from scratch.
[640.2s] **Luke Whiteman**: And it's not like, oh, we need to go, you know, build a database.
[643.2s] **Luke Whiteman**: And here is all the underlying elements of the database.
[645.2s] **Luke Whiteman**: And to build, like.
[646.3s] **Luke Whiteman**: Because this is.
[647.1s] **Luke Whiteman**: This is an expression of Architecture in the DOS system and the DOS primitives.
[652.4s] **Luke Whiteman**: And that's pretty probably why it's abstracted a little bit because obviously we are very familiar with all of the DOS systems and primitives.
[658.5s] **Luke Whiteman**: But we can do this intermediate step where you, we start to express this a little bit more like traditional engineering level architecture.
[670.4s] **Andrew Foong**: Yeah.
[670.9s] **Andrew Foong**: Okay, cool.
[671.7s] **Andrew Foong**: And then like, I guess like these tables, are they the transactional tables.
[675.1s] **Andrew Foong**: Do these live in DOS or do they live in.
[679.1s] **Luke Whiteman**: Yes, they live in.
[680.4s] **Luke Whiteman**: They live in dos.
[681.5s] **Luke Whiteman**: Got it.
[681.9s] **Andrew Foong**: Okay, cool.
[682.9s] **Luke Whiteman**: Yeah, so basically, and I, yeah, I kind of agree with this.
[686.1s] **Luke Whiteman**: Now looking at this, basically everything, everything here, from contribution margin down through the data master, the DOS data master, all of that basically lives in dos.
[706.4s] **Luke Whiteman**: Obviously the green things are sometimes outside DOS connections.
[710.7s] **Luke Whiteman**: Yeah, all of the very bottom those are processes within eight Sleep.
[715.4s] **Luke Whiteman**: And the, the middle layer between the data master and the bottom layer are.
[720.6s] **Luke Whiteman**: Those are things like the, you know, the first three are forms.
[725.1s] **Luke Whiteman**: There's a workflow.
[726.5s] **Luke Whiteman**: So those are in DOS as well.
[727.8s] **Andrew Foong**: Okay, so here is DOS land.
[730.7s] **Andrew Foong**: And then I would expect to have some bridge layer which is like eight Sleep land because like eight SLEEP services and you communicate through that.
[741.1s] **Andrew Foong**: And then eight Sleep is going to communicate where possible through like the outside world.
[748.3s] **Andrew Foong**: So like this is like the bridge, I think.
[751.4s] **Luke Whiteman**: Okay, that makes sense.
[752.4s] **Luke Whiteman**: Yeah, I understand, I understand.
[753.7s] **Luke Whiteman**: You, you want an expression of this that's organized by high level, highest order entity being like DOS 8 sleep and.
[763.5s] **Andrew Foong**: Then like Flexport and 3 PL systems should be here.
[767.0s] **Andrew Foong**: It's kind of confusing.
[767.8s] **Luke Whiteman**: Yeah, I guess I understand how you're.
[769.9s] **Luke Whiteman**: Yeah.
[770.2s] **Andrew Foong**: And then Medusa is in here, Stripe is out here.
[772.7s] **Luke Whiteman**: Yeah.
[773.5s] **Andrew Foong**: And then like the workflows themselves are helpful as well.
[777.2s] **Andrew Foong**: I think the thing that was a little confusing to me is like maybe this comes later.
[792.1s] **Andrew Foong**: But there is a.
[795.5s] **Andrew Foong**: Sorry, there is a.
[799.9s] **Andrew Foong**: Like there is the proposed workflow which you have here, and then there is an original workflow here and that needs to be mapped into here.
[812.0s] **Andrew Foong**: So we know like.
[813.2s] **Luke Whiteman**: Okay, sure, yeah, yeah.
[816.7s] **Andrew Foong**: Because then that's going to be our checklist to go.
[819.0s] **Andrew Foong**: Unless you guys have a different way of doing it.
[820.6s] **Andrew Foong**: But I was like thinking that's should be our checklist for like we're going to fuck up your world next and go from there.
[827.7s] **Luke Whiteman**: Yeah, that makes sense.
[828.8s] **Andrew Foong**: Okay.
[829.9s] **Andrew Foong**: And then the final thing was, and I know that we're still kind of aligning on like what the ideal process is, but it feels a little intangible right now.
[839.9s] **Andrew Foong**: Like, I don't know, like the supply side SKU creation process today, like create and bomb at a bomb, create, sku, edit, skew.
[848.4s] **Andrew Foong**: Like what does that look like?
[852.1s] **Andrew Foong**: Is that a form?
[855.1s] **Luke Whiteman**: Yeah, yeah.
[856.3s] **Luke Whiteman**: We can, we can, we'll expand that and clarify it in here.
[859.1s] **Luke Whiteman**: I agree it's a little abstracted I think mostly because of how familiar we are with the system obviously.
[863.9s] **Luke Whiteman**: Yeah.
[864.3s] **Luke Whiteman**: But I can, I mean like high level.
[866.1s] **Andrew Foong**: This is what it looks like.
[867.2s] **Luke Whiteman**: It's a form.
[868.4s] **Luke Whiteman**: The form is where data ingestion happens.
[871.9s] **Luke Whiteman**: Right.
[872.1s] **Luke Whiteman**: Like the user actually says, here's the sku I'm creating and here's the type and like here's where it's being sourced from or whatever.
[878.9s] **Luke Whiteman**: That information looks up to other tables like master data and pulls it in.
[882.9s] **Luke Whiteman**: So like they can only create suppliers from the supplier database unless they need to create a new supplier.
[888.1s] **Luke Whiteman**: That form triggers a workflow.
[890.6s] **Luke Whiteman**: The workflow writes data from the form into the relevant tables.
[895.4s] **Luke Whiteman**: There's other workflows that run when those tables have cells and records added to them.
[900.2s] **Luke Whiteman**: Those workloads are triggered and those workloads do other things.
[902.8s] **Andrew Foong**: Okay.
[903.2s] **Luke Whiteman**: So creation is done basically form workflows read data from the form, write it to different tables.
[910.9s] **Andrew Foong**: Okay, cool.
[911.9s] **Andrew Foong**: And then I'm just thinking like how this is going to play out.
[915.2s] **Andrew Foong**: We're going to need to do a one time backfill or somebody might say like I want to not have to do this like, like item by item.
[923.8s] **Andrew Foong**: So I want to bulk upload a sheet and something like that too.
[925.7s] **Andrew Foong**: You could support that as well?
[926.9s] **Luke Whiteman**: Yep.
[927.6s] **Luke Whiteman**: Okay.
[928.4s] **Luke Whiteman**: You can just drop, you can just drop for any form, download the schema and then.
[932.9s] **Luke Whiteman**: Perfect.
[934.9s] **Andrew Foong**: Okay, great, great, great.
[936.1s] **Luke Whiteman**: I think they'll like and kick off obviously.
[938.6s] **Luke Whiteman**: Yeah, we do a large scale migration and we will either do that from Excel sheets that you send us.
[944.4s] **Luke Whiteman**: If there's systems data lives we'll go pull the data from.
[947.4s] **Luke Whiteman**: But yeah, there's an initial large data migration to get everything in there.
[950.8s] **Andrew Foong**: Cool, awesome.
[952.0s] **Andrew Foong**: And obviously we couldn't have this conversation if you guys didn't already do all the work to put this together.
[956.1s] **Andrew Foong**: So you know, thanks for putting this out here so that I could give you comments and feedback on it.
[959.9s] **Luke Whiteman**: That's the whole point.
[960.8s] **Andrew Foong**: Yeah, that's all I had.
[963.3s] **Andrew Foong**: Any feedback from you so far?
[965.2s] **Luke Whiteman**: No, this is, this has been great.
[966.8s] **Luke Whiteman**: We honestly are really enjoying this.
[968.1s] **Luke Whiteman**: Like this was a fun one to map out because there is a lot going on here and yeah, what we like to do.
[977.2s] **Luke Whiteman**: The biggest piece of feedback is that I think that internally at eight sleep there is a lot of other things happening.
[985.9s] **Luke Whiteman**: Right.
[986.3s] **Luke Whiteman**: Like this is focused on the data, the data master, the catalog data, which you and I definitely both know is like the backbone to all of these things.
[994.2s] **Luke Whiteman**: There are a lot of other people that have other priorities.
[996.5s] **Luke Whiteman**: Right.
[996.9s] **Luke Whiteman**: Like Alicia has priorities around needing contribution margin calculations, but also like need to understand how the procurement process is actually getting.
[1004.9s] **Luke Whiteman**: Like, yeah, tactically, how does an operator go and do this?
[1008.1s] **Luke Whiteman**: Yeah, you really needs, like tactically, how do I do demand planning?
[1012.4s] **Luke Whiteman**: And we need to.
[1014.8s] **Luke Whiteman**: My opinion is that we need to bring all of these things together to tell the story of the like overarching system.
[1021.2s] **Luke Whiteman**: Even if these parts are the core kind of underlying atomic elements that go into that system to get stakeholder buy in, we need to wrangle all these other folks and get them on board and get them bought in.
[1034.4s] **Luke Whiteman**: And so that's, that's probably my biggest like observation visa feedback is that there are a bunch of different stakeholders.
[1040.8s] **Luke Whiteman**: We need to bring everyone together and get everyone aligned on like this is the full scope and make sure that their needs are addressed.
[1048.0s] **Luke Whiteman**: So that's, that's one.
[1050.0s] **Luke Whiteman**: The second piece of feedback is, and I'm curious, just like, get your thoughts on this.
[1054.1s] **Luke Whiteman**: Going through everything with Ryan yesterday.
[1056.1s] **Luke Whiteman**: This is my honest, like, you know, I don't know, technologist to technologist.
[1060.2s] **Luke Whiteman**: That was pretty, that felt a little scary to me.
[1062.6s] **Luke Whiteman**: I was like, this is a really cool what's been built, but the amount, like more or less, it seems like Ryan is trying to rebuild like Shopify as a backend, which is a huge undertaking.
[1073.8s] **Luke Whiteman**: Things like rbac, the entire integration layers.
[1077.6s] **Luke Whiteman**: There are a bunch of components that I heard kind of being rattled off there on this like October timeline.
[1083.7s] **Luke Whiteman**: And it's a little intimidating.
[1086.7s] **Luke Whiteman**: Like that's a ton, a ton of work.
[1088.7s] **Luke Whiteman**: And my, you know, I don't know that eight Sleep wants to be continuously managing and maintaining that robust of a system.
[1099.5s] **Luke Whiteman**: That's, you know, that's my read.
[1101.2s] **Luke Whiteman**: And I'm curious what your thoughts are and maybe you are like, no, we're totally geared up to do this and we have all the engineering talent and the data engineering chops to go and do that.
[1109.8s] **Luke Whiteman**: But frankly most product companies do not.
[1112.3s] **Andrew Foong**: I mean, Medusa is basically just an open source Shopify backend.
[1117.2s] **Luke Whiteman**: Yeah.
[1117.8s] **Andrew Foong**: So like it's there.
[1119.7s] **Andrew Foong**: I think it's got the frameworks and that's kind of like what we're leaning on.
[1125.0s] **Andrew Foong**: I would say, like, if you look at the, the interface, like this is basically Shopify.
[1130.5s] **Luke Whiteman**: Yeah, I agree on the interface level, but it, you know, it's.
[1135.2s] **Andrew Foong**: And then like, so I I mean when I was at Open Store and again like I'm sure there are much larger businesses being built on Shopify as well.
[1146.1s] **Andrew Foong**: But at some point you just like you can't go forward with Shopify and still do the level of customization that you need to on like add to cart and checkout and things like that for like growth iteration funnels.
[1159.8s] **Luke Whiteman**: That's.
[1161.2s] **Luke Whiteman**: So if you're using like Headless Shopify, I think you can get pretty, pretty refined in the customization of all that.
[1168.3s] **Andrew Foong**: Oh, like headless Shopify, like not using their like liquid templates and stuff like that.
[1174.0s] **Andrew Foong**: Yeah, you also, I mean, yeah, I think there's reasons to do it and reasons not to.
[1181.2s] **Andrew Foong**: I feel like that ship is kind of sailed.
[1183.6s] **Luke Whiteman**: Yes, I get that.
[1184.6s] **Luke Whiteman**: I get that sensitivity.
[1185.5s] **Andrew Foong**: Oh, ship is sailed.
[1186.5s] **Luke Whiteman**: Pun intended not to convince you guys to use Shopify.
[1188.8s] **Luke Whiteman**: Yeah, yeah, yeah.
[1189.8s] **Luke Whiteman**: Actually haven't come across a company of your scale at the enterprise level with your trajectory that is more or less saying we are going to go build the entire backend.
[1200.6s] **Luke Whiteman**: Like not just you know, some ability to aggregate order data but like you know, do catalog management.
[1208.6s] **Luke Whiteman**: Do like be the pim, be the oms, be the ims, do you all like even extract stripe from the checkout flow.
[1217.8s] **Luke Whiteman**: It's, it's pretty audacious.
[1218.9s] **Andrew Foong**: And so it.
[1219.4s] **Luke Whiteman**: I just like I'm probing a little bit into the.
[1222.6s] **Andrew Foong**: I did it with six engine at my last company.
[1225.0s] **Andrew Foong**: I did it with six engineers for 50 Shopify brands in six months.
[1231.9s] **Andrew Foong**: So I think it's doable.
[1234.2s] **Andrew Foong**: Yeah, we just have to.
[1235.6s] **Luke Whiteman**: How did you guys architect the whole thing?
[1237.0s] **Luke Whiteman**: Like what, how, how much of the backend were you guys consuming?
[1240.5s] **Andrew Foong**: Oh, it was amazing.
[1241.7s] **Andrew Foong**: We hired these two consultants who ran engineering and ops at Gilt and Casper Mattresses.
[1248.2s] **Andrew Foong**: And they're like what you have here is probably the right first class entities, but let's just shortcut you.
[1255.2s] **Andrew Foong**: This is what you're going to want in five years and just go build that and you'll be fine.
[1260.0s] **Andrew Foong**: And so we did that.
[1261.0s] **Andrew Foong**: We trimmed out some things.
[1261.9s] **Andrew Foong**: Like we weren't doing multiple 3 PL routing at the time, but we had catalog, we had inventory, we had an order management system, we had had a returns management system.
[1272.1s] **Andrew Foong**: Like things just were super easy to build on top of.
[1275.0s] **Andrew Foong**: We've approached it differently at eight sleep from what I've gathered in that we were before running a bunch of scripts to read Shopify metadata and proxy that to 3pls and it takes some dude 8 hours a day for whatever reason he built it like that and then so when they built Ship, the first thing that they were like was like, we can't keep doing this.
[1298.6s] **Andrew Foong**: We're going to start with fulfillments first.
[1300.7s] **Andrew Foong**: If you start with fulfillments first, you kind of like forget all the other shit that needs to go into fulfillments.
[1305.8s] **Andrew Foong**: So we, it's like we're building it backwards, but that's just how messy startups go sometimes.
[1313.3s] **Andrew Foong**: But we like I think our job is to create the first class entities that can power them and get them onto it.
[1319.8s] **Andrew Foong**: Like, like they can continue to help ops like with whatever Squeaky fire wheels, squeaky wheels out there.
[1327.2s] **Andrew Foong**: But we should be the ones saying this is what an E commerce business should be and we should build those systems and everyone else is going to snap onto it.
[1334.8s] **Luke Whiteman**: Yeah, yeah, makes sense.
[1337.3s] **Luke Whiteman**: And so does, does the strategy that we've laid out here make sense to you where Medusa or SHIP is continuing to function as this like order aggregation and integration layer and that is the right scope for all of that.
[1353.2s] **Luke Whiteman**: Is that like 100%?
[1357.1s] **Andrew Foong**: Because we have already.
[1359.6s] **Andrew Foong**: Okay, well I guess like sunk cost fallacy aside, right.
[1363.5s] **Andrew Foong**: If we were to start from scratch, I do think we want an order management system and we already have Ship and Medusa is kind of built for that.
[1371.3s] **Andrew Foong**: So I'd say yes to some degree.
[1373.3s] **Andrew Foong**: It has order routing, it has integrations with all three PLs.
[1379.3s] **Luke Whiteman**: Good.
[1380.7s] **Andrew Foong**: You know we can easily bring that information back.
[1382.7s] **Andrew Foong**: The website's already connected to it and stuff like that.
[1386.0s] **Andrew Foong**: Yeah.
[1386.3s] **Luke Whiteman**: And this is the website.
[1387.1s] **Luke Whiteman**: I looked at the website yesterday and like went into inspecting it a little bit.
[1390.8s] **Luke Whiteman**: Yeah.
[1391.3s] **Luke Whiteman**: Website you guys have completely moved off of Shopify.
[1394.0s] **Luke Whiteman**: The website is, is fully a front end experience with stripe based checkout elements.
[1398.9s] **Luke Whiteman**: Yeah.
[1399.7s] **Andrew Foong**: Yes.
[1400.1s] **Andrew Foong**: There are probably some subscriptions that are being recurring build by Shopify, but for the most part we're all Shopify.
[1410.4s] **Luke Whiteman**: Yeah, okay.
[1412.4s] **Luke Whiteman**: Yeah, I mean that sounds good to us.
[1413.7s] **Luke Whiteman**: We are.
[1418.2s] **Luke Whiteman**: I think you guys will be in a really, really good place if Ship continues can continue to function as your OMS integration.
[1427.6s] **Luke Whiteman**: And to some extent you're like API layers and you put in a composable system like DOS to handle everything upstream of that.
[1437.1s] **Luke Whiteman**: Like yeah, the supply, all the purchase, order management, all of that.
[1446.4s] **Andrew Foong**: Yeah, totally cool.
[1447.9s] **Andrew Foong**: Gives you the ability to like do.
[1449.3s] **Luke Whiteman**: All the contribution margin.
[1450.5s] **Luke Whiteman**: Like all the, any additional sort of data that you need to produce that is emergent from the supply side data will be supported by dos.
[1464.2s] **Luke Whiteman**: So I think that combination between those two things works.
[1467.0s] **Andrew Foong**: Yeah, exactly.
[1467.8s] **Andrew Foong**: I see DOS as like kind of being our supply chain.
[1472.0s] **Andrew Foong**: And Ops backend to some degree.
[1475.4s] **Andrew Foong**: But then like once we get into the website and fulfillment and customer facing side of things, I feel like we have those systems in place today and we shouldn't try to make DOS the transactional system for those because I think like those pieces are going to.
[1489.5s] **Luke Whiteman**: Yeah.
[1490.8s] **Andrew Foong**: Even ideally, like if we were to design this system correctly, we had infinite time of resources.
[1495.6s] **Andrew Foong**: You wouldn't even be dealing with the Flexport API.
[1497.7s] **Andrew Foong**: You'd be dealing with some internal service that like knows about freight, like freight service and like you could go to Flexport or whatever other.
[1507.5s] **Luke Whiteman**: Yeah, but it, like, look, I mean we're going to be able to, that is most of what is already architected in dos.
[1513.8s] **Luke Whiteman**: And so we're going to be able to handle a lot of that complexity for you guys.
[1516.7s] **Luke Whiteman**: And if over time you want to build your own services that work there, of course, personally I don't think you'll need to, but yeah, that makes sense.
[1525.4s] **Luke Whiteman**: And yeah, all that sounds good to us.
[1529.3s] **Andrew Foong**: Okay, cool.
[1530.2s] **Andrew Foong**: And then last thing you mentioned a lot of things going on at once.
[1533.0s] **Andrew Foong**: Yes, I do agree.
[1534.7s] **Andrew Foong**: What makes me nervous also is biting off more than we can chew and trying to do it all at once because I feel like there are some things that need to be built before you can even do demand planning.
[1545.3s] **Luke Whiteman**: Yeah, you have to build everything.
[1547.6s] **Andrew Foong**: Yeah, exactly.
[1549.2s] **Luke Whiteman**: Yeah, I agree with you.
[1550.8s] **Luke Whiteman**: I think there is a bit of phasing and messaging that is important here.
[1556.3s] **Luke Whiteman**: Right?
[1556.6s] **Luke Whiteman**: Like when stakeholders hear like, oh, this is just going to be the master catalog data system.
[1562.2s] **Luke Whiteman**: And they're like, oh, well, I'm getting screwed and I'm not getting demand planning.
[1565.5s] **Luke Whiteman**: And so the, the storytelling is a little bit of this, like, no, this is this core atomic element that we need in order that, that is coming as a phase two.
[1575.1s] **Luke Whiteman**: The phase two is not in two years.
[1577.2s] **Luke Whiteman**: The phase two is just immediately once we have all this master data in place and the data is flowing into the system.
[1581.9s] **Andrew Foong**: Well, I mean, I think when people ask for like I want demand planning, it's like, okay, what do you think goes into demand planning?
[1587.6s] **Luke Whiteman**: Right?
[1587.9s] **Andrew Foong**: It's like, did you freeze?
[1591.6s] **Luke Whiteman**: Yeah, I can still see.
[1593.5s] **Andrew Foong**: Okay, cool.
[1594.2s] **Andrew Foong**: But yeah, I, I mean the, the question I constantly get here is when can we have X?
[1598.5s] **Andrew Foong**: And then it's like, okay, what do you think goes into X?
[1601.7s] **Luke Whiteman**: Right.
[1602.2s] **Andrew Foong**: You have to kind of walk everybody here through that because I think they just straight up don't know or they do.
[1608.3s] **Andrew Foong**: It's like, it's like they know at a very shallow level.
[1610.6s] **Andrew Foong**: And so I think like that's going to be part of the storytelling as well, like.
[1613.5s] **Luke Whiteman**: Yes, I totally agree.
[1614.8s] **Luke Whiteman**: I totally agree.
[1615.3s] **Luke Whiteman**: I just think we also have to acknowledge that there are other components of the system outside of just the catalog.
[1624.2s] **Andrew Foong**: Yeah, catalog is your pilot project.
[1626.2s] **Andrew Foong**: If we do this, you get to do the other ones.
[1630.2s] **Andrew Foong**: Yeah.
[1630.6s] **Andrew Foong**: And I want to get you guys paid and I want this off.
[1633.1s] **Andrew Foong**: I want to stop thinking about it.
[1634.5s] **Andrew Foong**: So I want.
[1635.9s] **Andrew Foong**: I think we're aligned on getting it done.
[1640.2s] **Luke Whiteman**: Yeah.
[1640.8s] **Luke Whiteman**: Cool.
[1641.7s] **Luke Whiteman**: I don't know what's going on with my video, but.
[1644.1s] **Andrew Foong**: Okay, you're smiling.
[1645.1s] **Andrew Foong**: I'll take that same page.
[1646.4s] **Andrew Foong**: Good page.
[1647.1s] **Luke Whiteman**: Yeah, it looks good.
[1648.4s] **Luke Whiteman**: Now can.
[1650.1s] **Luke Whiteman**: You can hear me though, right?
[1651.0s] **Andrew Foong**: Yeah, I can hear you.
[1654.8s] **Luke Whiteman**: Yeah.
[1655.2s] **Luke Whiteman**: All that sounds good to us.
[1656.8s] **Andrew Foong**: Cool.
[1658.2s] **Andrew Foong**: Okay, sweet.
[1659.8s] **Andrew Foong**: Yeah, thanks for hearing me.
[1660.8s] **Andrew Foong**: Let me know if you have any more feedback.
[1662.0s] **Andrew Foong**: Let's just stay connected and we'll get this thing done.
[1667.6s] **Luke Whiteman**: Yeah, I'm.
[1668.1s] **Luke Whiteman**: I'm happy to put a recurring thing on the calendar for you and I to connect, but also, I know, like, we're both very active in slack, so.
[1674.1s] **Luke Whiteman**: So you can just.
[1674.8s] **Luke Whiteman**: Hey, that's fine with me.
[1676.5s] **Andrew Foong**: Okay, cool.
[1677.9s] **Andrew Foong**: Yeah, why don't we just do, like ad hoc?
[1680.0s] **Andrew Foong**: As we think about it right now, my calendar is usually pretty open and you can probably find time, same day, to chat with you on anything.
[1686.9s] **Luke Whiteman**: Okay, cool.
[1687.7s] **Luke Whiteman**: That's fine.
[1688.3s] **Luke Whiteman**: My calendar is usually pretty fucked these days, but I can move stuff around, so that's all good.
[1693.5s] **Andrew Foong**: Okay, cool.
[1695.0s] **Andrew Foong**: And I also want to be respectful of your calendar, too.
[1698.8s] **Andrew Foong**: So if your calendar is pretty fucked and there's like a day or time that works for you, just let me know.
[1702.9s] **Luke Whiteman**: Yeah, let's just.
[1703.5s] **Luke Whiteman**: Let's just do it ad hoc and if it becomes a problem, then I'll let you know.
[1706.8s] **Andrew Foong**: Okay, cool.
[1708.8s] **Luke Whiteman**: And I'll talk to Sean.
[1711.0s] **Luke Whiteman**: We'll do some.
[1712.7s] **Luke Whiteman**: We'll add some fidelity to the diagram, and then I think.
[1717.8s] **Luke Whiteman**: Yeah, we're good to go on.
[1718.8s] **Luke Whiteman**: That.
[1721.9s] **Andrew Foong**: Sounds good.
[1723.1s] **Luke Whiteman**: Cool.
[1724.1s] **Luke Whiteman**: All right, man.
[1725.8s] **Luke Whiteman**: Talk soon.
[1727.3s] **Andrew Foong**: Talk soon.
[1727.8s] **Andrew Foong**: Have a good one.
[1728.4s] **Andrew Foong**: Bye.
