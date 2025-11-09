# Eight Sleep Deep Dive

_Date: 2025-07-14T19:30:00.000Z_

## Speakers
- Alicia Arntson (id: 0)
- Luke Whiteman (id: 1)
- Wiley Jones (id: 2)
- Andrew Foong (id: 3)

## Transcript

[1.1s] **Alicia Arntson**: Let me see in Andrew's with Julian.
[3.9s] **Alicia Arntson**: I think he's on this, right?
[6.6s] **Luke Whiteman**: Let's see if he's on the invite.
[8.0s] **Alicia Arntson**: Yeah.
[8.5s] **Alicia Arntson**: Yes.
[11.6s] **Alicia Arntson**: All right, let me just see.
[14.3s] **Wiley Jones**: I'm going to have to jump off in a couple minutes because I have a conflict.
[17.2s] **Wiley Jones**: Hey, I think Luke's driving.
[20.5s] **Wiley Jones**: But yeah, it's been super fun since I've been back and I've been catching up on everything.
[27.5s] **Wiley Jones**: Um, and it sounds like last convo with, with your guys team is great.
[33.4s] **Wiley Jones**: But I think from our side, like my big, you know, kind of big picture question is like what are the.
[41.1s] **Wiley Jones**: And maybe good thing to cover on this side, you know, of the call is like what are the things that as an organization are painful enough that you guys are really evaluating the comprehensive like operations and finance as it relates to the netsuite implementation?
[61.1s] **Wiley Jones**: We literally were having this exact same conversation this morning with like a, another very large brand, probably about the same size as you guys.
[67.6s] **Wiley Jones**: And I was like getting the details mixed up but it's one of those things where the, from, from your guys set up to with theirs.
[75.5s] **Wiley Jones**: But what was just helping me refresh and I caught up with Luke a little bit about this.
[80.6s] **Wiley Jones**: But um, what was the timeline you guys are actually looking at of going through some like large changes on your guys's netsuite implementation?
[87.3s] **Wiley Jones**: Was that something that was for this year or is it next year?
[90.0s] **Alicia Arntson**: I think that's sort of the question of the day, to be honest.
[92.9s] **Alicia Arntson**: Um, like I just think there's a.
[96.0s] **Alicia Arntson**: And Andrew could speak to this more if when he joins but because he, he's going to have to be involved in kind of helping us lead this.
[104.5s] **Alicia Arntson**: But we have a, we've had a lot of focus on cleaning up our data which obviously we learned is critical before we do anything else.
[113.0s] **Alicia Arntson**: But the data cleanup hasn't even been on the accounting side yet.
[116.4s] **Alicia Arntson**: There's just been so focused on other areas.
[118.8s] **Alicia Arntson**: So I mean we are working with a netsuite renewal like date.
[126.2s] **Alicia Arntson**: I think it's in end of Jan or February next year.
[129.5s] **Alicia Arntson**: So we need to figure out something, you know, by then we have a little bit of time but the question becomes, you know, do we, do we scale back netsuite to just a GL and maybe a few other specific things that we need capability for until we figure out what the long term plan is.
[148.9s] **Alicia Arntson**: But my guess is from sitting where I am today with what I do know, not knowing what like Andrew's, you know, roadmap looks like and what he thinks priorities are, etcetera it's going to be a while before we, yeah.
[164.0s] **Alicia Arntson**: Get to like a place where we're like, okay, we have resources dedicated to now focus on accounting versus growth and this and that and the third, you know, wait our turn for better or for worse.
[178.4s] **Alicia Arntson**: And I don't, I mean I, I kind of got a sense from Andrew that, that there's a sense that some of these things that we think we can solve internally.
[186.5s] **Alicia Arntson**: I personally would be shocked if we think we can do this ourselves, but you know, I think some of it is a little bit of a lack of understanding from others, you know, of like what truly the needs are and what is the mess that we're contending with.
[199.6s] **Alicia Arntson**: Oh, here's Andrew.
[200.4s] **Alicia Arntson**: So maybe he can speak.
[201.2s] **Alicia Arntson**: But you know, I, I think it's just there's a, there's a lot of work to do.
[206.6s] **Wiley Jones**: Yeah, yeah, makes sense.
[210.9s] **Alicia Arntson**: Wiley was just asking like, you know, what our timeline is and kind of where we're at and things like that.
[216.5s] **Alicia Arntson**: And I was just saying you probably have a better sense.
[219.5s] **Alicia Arntson**: But I said, I mean, I don't think we're going to get to like a full scale accounting focused system implementation for quite some time.
[228.1s] **Alicia Arntson**: But I just said that we have a NetSuite renewal in Jan. Feb. Next year.
[232.9s] **Alicia Arntson**: So we have to figure out something even if it's just we're going to scale back netsuite to just a very basic bare bones and then we're just going to figure out the rest.
[241.7s] **Alicia Arntson**: So.
[242.9s] **Alicia Arntson**: Yeah, I don't know what context you want to share, if any, Andrew, but that's what we were talking about.
[247.5s] **Andrew Foong**: Yeah.
[248.1s] **Andrew Foong**: As from my standpoint, my focus right now is making sure we have the data.
[255.3s] **Andrew Foong**: It's producible in a somewhat consistent way and both accurate and complete.
[262.8s] **Andrew Foong**: And so the thing that we're starting with right now is inbound freight cost, which is one of our COGS components.
[269.1s] **Andrew Foong**: Our goal is to get down to contribution margin.
[273.4s] **Andrew Foong**: I think if we have that laced end to end and at least produced without, mostly produced without any manual spreadsheet mangling on the OP side, then we've got something that we can put somewhere that should be useful to accounting.
[294.4s] **Andrew Foong**: That's kind of the way I'm thinking about the problem right now.
[297.9s] **Andrew Foong**: And then like timeline wise, we're working on that.
[300.8s] **Andrew Foong**: I want to get contribution margin by the end of the quarter.
[304.5s] **Andrew Foong**: So like October 1st.
[308.1s] **Andrew Foong**: That is somewhat contingent on me hiring a great data engineer to help us wrangle all of this.
[314.9s] **Andrew Foong**: But we're proceeding right now with the team, we got.
[320.4s] **Wiley Jones**: Yeah, all this sounds.
[322.5s] **Wiley Jones**: Yeah.
[323.0s] **Wiley Jones**: Very familiar.
[324.4s] **Wiley Jones**: So also, it's great to meet Andrew because we haven't, I don't think we chatted last time, but the, you know, I think the, there's kind of two ways that we have seen this go for companies that are in your guys's position and it's like a, it's more of like a big picture philosophical question of like, do you want to work backwards or do you want to work forwards?
[350.1s] **Wiley Jones**: And the working forwards is the like, let's get to contribution margin and like solve a hair on fire problem for the business.
[357.4s] **Wiley Jones**: And then you coalesce it with the let's work backwards against the renewal date.
[362.5s] **Wiley Jones**: Like it's.
[363.0s] **Wiley Jones**: You kind of take those two frameworks and you put them together and figure out like, how do we turn over a lot of stones in the process of getting to contribution margin?
[371.4s] **Wiley Jones**: That allows us to figure out what the bigger picture architecture needs to be so that we can chart a course for the correct module setup, the correct integration setup, and end to end testing of it by a point in time.
[386.1s] **Wiley Jones**: That allows you guys to go into a NetSuite renewal and say like, hey, this is actually what we need.
[391.0s] **Wiley Jones**: We have the right systems in place across operations and finance such that we can feel confident that we will turn on or turn off whatever functionality that they go into the renewal with.
[400.8s] **Wiley Jones**: Um, the, like, the, the big philosophical question is like, you know, carving out the focus to either work forward or backwards as like an organization.
[411.0s] **Wiley Jones**: That's where we tend to be consultative.
[415.7s] **Andrew Foong**: And where do you think, like when you say work forwards or backwards, like what, you give me an example of each one.
[422.2s] **Wiley Jones**: Yeah, so working forwards is exactly you described, which is like, let's take a.
[426.8s] **Wiley Jones**: The things that are like, if we did a cursory audit of, you know, let's just say we use screen share, we go through your existing NetSuite implementation and then we go and look at all the spreadsheets where you're basically piling in and manually reconciling and figuring out like in some time period what contribution looks like based on the things that are well understood and well known today, maybe on like the receivable side of things or like the way the sales orders works, production data, inventory data, but then like the freight cost, like you're saying, is like a complete unknown and it just gets like it's completely missed.
[460.2s] **Wiley Jones**: Then you could say that's working forwards.
[461.7s] **Wiley Jones**: Like if we can chart a course towards contribution, by the end of Q3, we will have a lot of really good stuff in place.
[466.9s] **Wiley Jones**: Going into the Net fleet renewal, feeling confident that we know exactly what pieces are missing and what projects we want to schedule out beyond just getting a contribution margin or just getting working backwards is like what is the like core buckets of stuff that's not working well.
[481.6s] **Wiley Jones**: And then you break those down into its contribution margin plus these six other things that need to get done, like sales tax or real time inventory tracking across three PLs or you know, order management across a bunch of channels or returns or you know, whatever.
[496.2s] **Andrew Foong**: I've done this type of project probably five, six times in my career already in like, I think about the most like what has been the most successful.
[507.5s] **Andrew Foong**: To me it's usually like starting with a desired output or input into some system.
[515.8s] **Andrew Foong**: So like, you know, Alicia, if that involves you uploading a series of reports into or series of data sets maybe into NetSuite today, starting with those and going backwards from there is usually, I feel like probably more productive because then it's like instead of recreating the entire system from scratch, you're kind of like starting with here's what we know today and it should be no worse than today and then going backwards from there and like correcting things through that channel.
[544.8s] **Andrew Foong**: And it could be process updates, it could be cooling updates or like system like data integrity.
[550.9s] **Andrew Foong**: It could be accuracy, completeness definitions of like what the core business metrics we need to upload are.
[556.2s] **Andrew Foong**: But I feel like that might be like some more straightforward productive exercise.
[562.5s] **Wiley Jones**: Yeah, totally makes sense.
[565.4s] **Wiley Jones**: Contribution by margin by the end of Q3, like reconciling all the inputs to that, to getting to that answer.
[572.1s] **Wiley Jones**: That's like a, you know, that's, let's say that's like one big boulder.
[575.8s] **Wiley Jones**: What are the other big ones that you're focused on?
[578.1s] **Wiley Jones**: Just so I can kind of put those all together in my head.
[582.3s] **Andrew Foong**: I think that's really it from a financial data platform.
[585.8s] **Andrew Foong**: There's also the consumer data platform on the other end, which is going to be like tying purchases to product activity and stuff like user activity.
[593.8s] **Andrew Foong**: But I think that's probably out of the scope of this conversation.
[598.1s] **Andrew Foong**: Maybe like Alicia, when you envision this system, it's probably a question for you.
[604.4s] **Andrew Foong**: It's like today you upload stuff to netsuite and you close the books monthly.
[610.1s] **Andrew Foong**: I'm sure there's other accounting activities you do too.
[613.0s] **Andrew Foong**: Like if we start with, you know, maybe the most painful one there or the one that you have the least faith in, maybe like, you know, just creating a list of those Things, those outputs that we need can be useful.
[626.7s] **Andrew Foong**: Right?
[627.0s] **Andrew Foong**: So, like, if you, you know, inbound freight costs is one that we're working on now, I want to make sure it works not just for like, you know, Leon and Sandy, but also works for you.
[637.8s] **Andrew Foong**: And we're also kind of helping Nick me with the inputs to creating that along the way.
[642.4s] **Andrew Foong**: So I feel like maybe that's kind of how I'd approach that.
[645.1s] **Andrew Foong**: I know that freight cost is only one small input to all of the things that you need, though.
[650.7s] **Wiley Jones**: Yeah.
[651.2s] **Luke Whiteman**: And in many ways this is very analogous to our actual onboarding and install process where we try to say, okay, what's your overall system like?
[659.2s] **Luke Whiteman**: All the different places where data lives, what's this outcome you're trying to get to?
[663.1s] **Luke Whiteman**: Sometimes it looks like literally, like, send us a spreadsheet so we can understand the schema of what you're trying to generate and then our team helps, like, okay, let's see what, how everything needs to be connected together and how that passes either through or by DOS in order to output that.
[677.1s] **Luke Whiteman**: So, yeah, I mean, just plus one like this.
[679.1s] **Luke Whiteman**: This can be a very effective exercise for us and to Wiley's point, like an area where we can be quite consulted.
[689.4s] **Alicia Arntson**: I mean, I guess, Andrew, maybe for benefit of the call, I think this was one thing I like.
[694.3s] **Alicia Arntson**: Are you thinking we will just build everything in house with like, tooling and spreadsheets etc, outside, like, and not really utilizing other platforms and systems?
[704.1s] **Alicia Arntson**: Is that kind of where your head's at?
[705.9s] **Andrew Foong**: I think the challenge is using other platforms and systems is you create a second source of truth.
[712.3s] **Wiley Jones**: Right.
[712.7s] **Andrew Foong**: Like if DOS becomes a source of truth, like query that data or understand why it got to that answer, I feel like being able to do that is very difficult.
[725.0s] **Andrew Foong**: So what I've seen in most or like all places that I've done this is the internal team creates the final data set and pushes it into like a netsuite or something else, or at least like very close to the final data sets that you need.
[741.4s] **Andrew Foong**: But, you know, I'm definitely open to new ideas if there's a better way of doing things.
[745.4s] **Andrew Foong**: I just don't want to have to answer questions about, like, why does DOS say our revenue was, you know, $200,000 today and the other reports that we have say revenue was 500,000?
[761.6s] **Andrew Foong**: Like, yeah, you know, being able to.
[765.1s] **Andrew Foong**: Because then we'll have to.
[765.9s] **Alicia Arntson**: Well, some of that's going to be inherent in that.
[767.6s] **Alicia Arntson**: There will be just different reports that say different numbers.
[771.1s] **Alicia Arntson**: Like, you know, one report says Bookings.
[773.5s] **Alicia Arntson**: And one report says as revenue.
[776.0s] **Alicia Arntson**: And one report someone excludes this for some specific purpose.
[780.2s] **Alicia Arntson**: And another, you know, so there's inherently.
[782.1s] **Wiley Jones**: Going to naturally knowing the query that.
[784.2s] **Andrew Foong**: Produces both numbers allows you to easily or not easily, but at least figure out what the difference is.
[789.3s] **Andrew Foong**: Like today somebody will tell me, hey, it looks like we had a spike in orders on Stripe.
[793.9s] **Andrew Foong**: I was like, okay, what does that mean?
[795.7s] **Andrew Foong**: Okay, Stripe is like actual money landed in the account versus what we're reporting here is something else.
[802.7s] **Andrew Foong**: But in order to figure that out, I had to go read like bunch of Stripe docs talked to the support was not useful.
[807.9s] **Andrew Foong**: Things like that.
[808.6s] **Andrew Foong**: I feel like that's just pain in the ass that I would rather not have to do.
[814.2s] **Luke Whiteman**: Yeah, yeah.
[815.4s] **Wiley Jones**: I guess there's a main kind of like philosophical point of view about this, which the way we think about this is like Your point is 100% correct, that there needs to just be one place where everything eventually ends in rest.
[830.6s] **Wiley Jones**: And you know, we can think about that as like the, the place where stuff is stored being like your actual erp.
[839.7s] **Wiley Jones**: I guess the question right now is just like, are you able to get most of the pieces of business data into that system in the structure you need it to without lots of manual intervention and human cleanup before it gets committed in?
[852.2s] **Wiley Jones**: Because that's I think what most of our exercise with companies at your guys side is like.
[858.7s] **Wiley Jones**: That's actually where we spend a lot of time is not establishing a second system of record, but being able to provide the off chain outside of system cleanup before committing into the system of record.
[871.6s] **Wiley Jones**: Because getting, as you said, getting NetSuite to go in and actually report across all the different functionalities in the order management side, the inventory management side, the payables procurement side, the manufacturing side, customer support, all the things, it's usually not good as a data platform.
[887.9s] **Wiley Jones**: It's very good as a application layer.
[891.0s] **Wiley Jones**: Like I click around and see what the status of an order is or a transaction Is and so 100% aligned on that.
[898.0s] **Wiley Jones**: But I guess is that like philosophically what you're thinking of right now or how does that all fit together?
[903.0s] **Wiley Jones**: Are you wanting to do all that inside of NetSuite or are you guys going to go build a bunch of stuff yourself to make that work?
[909.9s] **Andrew Foong**: Yeah, I mean I can go first Alicia, but you know, you let me know.
[914.6s] **Andrew Foong**: Like I, I would imagine that we produce the data that Alicia needs to upload to NetSuite today.
[924.6s] **Andrew Foong**: So like if you're, I mean, I don't actually, I don't know what the NetSuite process is today.
[928.0s] **Andrew Foong**: Like do you have a report that you upload into it?
[930.0s] **Andrew Foong**: Is it like connecting a bunch of different data sources?
[932.5s] **Alicia Arntson**: There's really no direct connections.
[934.4s] **Alicia Arntson**: There's literally no direct connections to NetSuite.
[936.8s] **Alicia Arntson**: Everything is us manipulating spreadsheets and basically uploading end journal entries.
[943.1s] **Alicia Arntson**: So there's no raw data that goes into netsuite and is transformed in any way.
[951.1s] **Alicia Arntson**: Like if I think about the COGS process, for example, like we didn't get to the NetSuite implementation as it should be, but generally speaking, like COGS are like kind of getting automatically calculated as like pos enter the system and then invoices and receipts are cash, like receipts of the inventory associated against those POS and things like that.
[975.6s] **Alicia Arntson**: I don't see how we're going to manage that outside of a system.
[980.9s] **Alicia Arntson**: So whether that.
[981.6s] **Alicia Arntson**: I don't really care what system it is.
[983.9s] **Alicia Arntson**: I just don't see how with the systems I'm aware of that we have today, how we're going to do that.
[990.2s] **Alicia Arntson**: Except Excel, which I don't know is.
[993.9s] **Alicia Arntson**: That's where we're at today.
[995.0s] **Andrew Foong**: Yeah.
[997.0s] **Alicia Arntson**: So I don't know that last part.
[998.7s] **Andrew Foong**: It's.
[999.1s] **Andrew Foong**: You mentioned that we'll have cogs and then what are the things you needed to do in Excel?
[1005.9s] **Alicia Arntson**: Well, cogs.
[1007.0s] **Alicia Arntson**: Cogs right now is static and by nature it should not be static.
[1011.9s] **Alicia Arntson**: So what we're.
[1012.6s] **Alicia Arntson**: The COGS that we're using are not 100% accurate because what a system should be doing is every time there's like a change in a versioning and things like that, or like a PO changes, you know, this 10 units of a batch, all that should be getting average costed in a system as part of like an automatic calculation.
[1034.2s] **Alicia Arntson**: So that doesn't happen in Excel Google Sheets.
[1037.0s] **Andrew Foong**: I think that's the process that SMA and SMA presented to you the other day where he's going to be getting new purchase order information, shipment data to Flexboard and stuff like that.
[1049.6s] **Alicia Arntson**: But maybe that's not pogs though.
[1052.2s] **Alicia Arntson**: That's just inbound.
[1053.4s] **Andrew Foong**: I see.
[1054.4s] **Alicia Arntson**: Yeah.
[1054.8s] **Alicia Arntson**: So I guess, yeah, I mean, and I know you and I haven't gone into detail on this.
[1058.6s] **Alicia Arntson**: I'm just trying to like understand how we do some of that in Excel with like purchase order, inventory, receipt to then big factor into this sort of big automatic process for.
[1072.4s] **Andrew Foong**: I mean, I guess you're like we're going to need that data anyways for contribution margin, right?
[1077.5s] **Alicia Arntson**: Yeah.
[1078.0s] **Andrew Foong**: So if like right now we're focused on inbound freight costs.
[1081.3s] **Andrew Foong**: And then if there's like receivables or receipts at the warehouse and then there's probably shipping costs, warehouse costs and things like that.
[1091.3s] **Andrew Foong**: I feel like that's all data sources we're going to need to get from somewhere anyways.
[1095.9s] **Andrew Foong**: And I don't know if like, like, yeah, I agree.
[1100.0s] **Andrew Foong**: Right.
[1100.5s] **Alicia Arntson**: But right now POS are in Excel.
[1103.4s] **Andrew Foong**: Yeah.
[1103.9s] **Andrew Foong**: Have the data sources.
[1105.3s] **Andrew Foong**: It's just going to be that same exercise we did for freight costs for all these other ones.
[1109.3s] **Andrew Foong**: But it's going to be go get the data and then you can combine it together.
[1113.8s] **Andrew Foong**: We can do that automatically as long as we know how you want to combine it.
[1118.3s] **Andrew Foong**: And then we can create a final data set which you will need to know what the report columns are, how you want to view it.
[1126.4s] **Andrew Foong**: Is it like product name, product, SKU and all the cost breakdowns, like what does that look like?
[1135.1s] **Andrew Foong**: And then that final data set goes somewhere.
[1137.8s] **Luke Whiteman**: Right.
[1138.1s] **Andrew Foong**: But I feel like it's working backwards from that.
[1140.6s] **Andrew Foong**: Like what is your ideal output?
[1143.7s] **Andrew Foong**: And then we can trace it back to what all the inputs are, make sure that we have a process and turn all those inputs together into that one output.
[1152.2s] **Alicia Arntson**: Okay.
[1153.0s] **Andrew Foong**: I don't know is there is.
[1154.0s] **Alicia Arntson**: So I guess, I mean, I guess what, I don't, I just.
[1157.2s] **Alicia Arntson**: What I'm hearing is that we're going to do this all internally.
[1159.6s] **Alicia Arntson**: So I don't want to waste DOS's time.
[1163.3s] **Alicia Arntson**: I guess I'll just kind of stay tuned to how we're going to do this internally.
[1167.7s] **Andrew Foong**: Yeah, I mean, I guess, like where could DOS help in this process knowing that or am I, I don't know, not thinking about this process correctly.
[1174.6s] **Andrew Foong**: Do you have any other recommendations?
[1177.5s] **Wiley Jones**: Well, I think the main question here is like the business as you're describing it, like, like, you know, I worked on a lot of similar products and I have a high level structure in my head.
[1189.8s] **Wiley Jones**: You know, you guys have contract manufacturers, you buy a bunch of components, the contract manufacturers produce stuff, you ship them over to warehouses, warehouses fulfill the customers, customers send them back.
[1199.7s] **Wiley Jones**: You know, you refurb them, things like that.
[1201.9s] **Wiley Jones**: And there's a cycle of physical goods and then there's a cycle of dollars that's attached to those physical goods and you track both of those things and they're roughly loosely coupled.
[1210.4s] **Wiley Jones**: And so I think the question is what are the boundary conditions today and how are those pieces of data being programmatically brought in through those boundary conditions into the context of the company?
[1220.9s] **Wiley Jones**: I think that's where in the case of procurement Bunch of purchase orders are getting kicked out for GPU vendor and plastic injection molding and cms.
[1230.2s] **Wiley Jones**: And you can sign a bunch of material over to the CMS and then the CMS bill you for balances and so on.
[1234.9s] **Wiley Jones**: And is that all going to get reported on inside of a system like NetSuite?
[1240.2s] **Wiley Jones**: Is that data already inside of a system like NetSuite or do you need an integration layer to bring it into NetSuite so you can generate those reports?
[1246.8s] **Wiley Jones**: Or is it something that, like your team is going to go in and tool at each step, like basically almost borderline telemetry to then push it into a data warehouse that then you will pull reports on, then they will upload.
[1258.9s] **Wiley Jones**: That's where like, that's the breakdown that we usually see is the, like, functional data engineering getting connected into like the physical world.
[1267.5s] **Wiley Jones**: That's where we spend all of our time.
[1271.0s] **Andrew Foong**: Got it.
[1272.1s] **Luke Whiteman**: And as users actually, like Andrew, you know, what you're describing seems like a large area where you're focused on is the orchestration of all the data that needs to move around business in order to get in rest to its endpoint in the right format, which huge problem.
[1286.6s] **Luke Whiteman**: Like everyone struggles with that a lot.
[1289.1s] **Luke Whiteman**: Part of the complexity that we usually really like to target and help customers with is, to Wiley's point, tying that to the actual physical operation that manipulates that data.
[1300.5s] **Luke Whiteman**: And so imagine that you're the user, like, you know, one of your folks in the procurement team or, you know, in the warehouse team, and they're actually like, oh, hey, I needed to go into this purchase order and change something because the vendor called me and something's changed.
[1313.1s] **Luke Whiteman**: And now you have to also build an orchestration layer that can handle all that change as it throws flows back into the data and updates and rewrites all the data.
[1322.1s] **Luke Whiteman**: But additionally, you want to be able to kind of traverse all of your data to triage where those changes occurred and where there may be discrepancies to make sure that Alicia, as you know, her team is closing books.
[1332.7s] **Luke Whiteman**: They can actually do that.
[1333.8s] **Luke Whiteman**: And so typically, like tying together the data aggregation and orchestration and movement to the actual artifacts that people are touching and manipulating is really helpful for the.
[1345.2s] **Andrew Foong**: Basically, where DOS can help then, is putting structure around the source data that we would use in the aggregation layer.
[1356.8s] **Luke Whiteman**: And the actual user experience of creating and modifying that source data.
[1361.8s] **Andrew Foong**: Got it?
[1362.3s] **Andrew Foong**: Got it.
[1363.5s] **Wiley Jones**: That's actually also another part of it, which is it does all three.
[1367.2s] **Wiley Jones**: There's the interface by which people interact with the data.
[1370.4s] **Wiley Jones**: There is the Actual structure on the data itself being, you know, kind of these like for accounting speak.
[1375.8s] **Wiley Jones**: It's like a bunch of sub ledgers basically that you can like spin up on the fly that you can use to maintain how you think about returns or how you think about inventory or whatever.
[1383.3s] **Wiley Jones**: And then the last part is actually the, from the business user perspective, like business level concept ETL as opposed to like, you know, and business users are like, I don't want to think about like dropping a column or properties on a, you know, like data lineage.
[1398.8s] **Wiley Jones**: They're like, I need to take our purchase orders and then iterate over them and figure out which ones meet these conditions because these are consigned and these ones weren't consigned.
[1408.0s] **Wiley Jones**: And then I need to have that map to our payables.
[1409.7s] **Wiley Jones**: And like that's a transformation that you know, normally people would maybe go through by hand or it'd be done in the background in a NetSuite implementation.
[1416.7s] **Wiley Jones**: And we can help set up various, you know, kind of idiosyncratic mappings that are specific for the companies we work with.
[1423.9s] **Wiley Jones**: And we do that all the time on both the, you know, the order management side and on the procurement side quite regularly.
[1430.7s] **Andrew Foong**: Got it, got it.
[1433.9s] **Andrew Foong**: Cool.
[1439.2s] **Andrew Foong**: Then I guess like if you were to tap into those source systems and create process or I mean it's almost like data entry management, right?
[1452.4s] **Wiley Jones**: Yeah.
[1454.0s] **Wiley Jones**: I don't know if last time, Luke.
[1457.1s] **Andrew Foong**: If you were showing in this case.
[1458.6s] **Wiley Jones**: With Andrew, like how some of the stuff looks in the product, but it's a mix of.
[1464.3s] **Wiley Jones**: The joke that I make is it's like we put together airtable, Retool and Zapier and we made them all gray.
[1469.6s] **Wiley Jones**: We made them work together better so that it feels enterprise.
[1473.4s] **Wiley Jones**: But the idea is that it's like you're either doing stuff by hand or it's automated.
[1477.3s] **Wiley Jones**: There's no other modality.
[1479.0s] **Wiley Jones**: Right.
[1479.2s] **Wiley Jones**: And so if it's automated.
[1481.2s] **Wiley Jones**: Yes, great.
[1481.9s] **Wiley Jones**: We can actually pull data out of your guys's Flexport account.
[1484.7s] **Wiley Jones**: Like we have a Flexport integration.
[1486.1s] **Wiley Jones**: We also have non flexport carriers that we pull data from.
[1490.0s] **Wiley Jones**: Like a carrier management integration that we support natively in the system and you can track mbls and dols and all that kind of stuff for all the non Flex port.
[1498.1s] **Wiley Jones**: Right.
[1498.4s] **Wiley Jones**: You guys do and you fulfill out to an inquiry via, you know, ups.
[1502.9s] **Wiley Jones**: Okay, we can pull that data in also.
[1505.5s] **Wiley Jones**: So it's a pre built integrations platform, but the workflow logic on top of it and the data storage that you need in order to clean it up and visualize it before you commit it back into the system of record.
[1515.9s] **Wiley Jones**: That's how companies use it when they're using it in tandem with existing systems like NetSuite.
[1520.7s] **Wiley Jones**: Some companies we work with just don't even have the netsuite piece.
[1523.2s] **Wiley Jones**: They just put it all in our system.
[1525.2s] **Wiley Jones**: And that's totally fine too, but that is obviously not always on the table.
[1530.6s] **Luke Whiteman**: Yeah.
[1532.0s] **Luke Whiteman**: Situations, Andrew, just.
[1533.2s] **Luke Whiteman**: I think this is probably slightly relevant to what you've been exploring thus far is we also act as the data warehouse and that layer for the customers and give you access to the data warehouse.
[1543.8s] **Luke Whiteman**: So if you.
[1544.2s] **Luke Whiteman**: There are situations where you do need to build your own tooling or processes or reporting, we think most of that can be built directly in dos, but of course the data is yours and so we give you access to that.
[1554.3s] **Andrew Foong**: Cool.
[1554.6s] **Andrew Foong**: How do I get access to it?
[1557.1s] **Luke Whiteman**: Just through etl.
[1558.6s] **Andrew Foong**: Got it.
[1559.1s] **Andrew Foong**: So you would like, export it to my Snowflake warehouse or something?
[1562.3s] **Andrew Foong**: Correct?
[1562.7s] **Wiley Jones**: Yep, yep.
[1565.5s] **Wiley Jones**: It's just object store snapshots.
[1567.6s] **Andrew Foong**: We can just send them straight over.
[1571.4s] **Andrew Foong**: When you say object store snapshots, like, like, go ahead.
[1578.0s] **Luke Whiteman**: Yeah, yeah.
[1578.7s] **Wiley Jones**: So like, like let's say you're using Snowflake and you have like a landing zone that is just a bunch of like, you know, unduped tables.
[1588.0s] **Wiley Jones**: What we will do is we'll actually just take all of our tables and they'll get snapshoted on a cadence and then put in your guys's object store.
[1596.9s] **Wiley Jones**: Like, you know, let's say it's just in AWS or gc.
[1600.6s] **Wiley Jones**: And then per table, you'll have every single transaction or every single snapshot and then you'll use like whatever your, like merge, mapping, deduplication and Snowflake can do to do the compaction.
[1613.5s] **Wiley Jones**: And so it's pretty standard workflow from that sense.
[1617.1s] **Wiley Jones**: That way you have complete time travel capabilities.
[1619.3s] **Wiley Jones**: Like you can go back and look at what it was in the past.
[1622.4s] **Wiley Jones**: We're not going to treat it like a database.
[1623.9s] **Wiley Jones**: We're going to just give you snapshots so that you can do all the time travel you need and all the replay you need and all that stuff.
[1629.2s] **Andrew Foong**: I see.
[1630.1s] **Andrew Foong**: Okay, that sounds interesting.
[1639.5s] **Luke Whiteman**: Cool.
[1643.5s] **Wiley Jones**: Yeah.
[1643.8s] **Luke Whiteman**: And then is there anything else?
[1644.8s] **Luke Whiteman**: I know we talked about this a little bit last time, but we haven't connected with.
[1647.5s] **Luke Whiteman**: I think it was Joe on the operations side, the area that would be interesting to explore and hear a little bit about, like.
[1654.2s] **Luke Whiteman**: Yeah, what are the big pain points over there?
[1655.7s] **Luke Whiteman**: And see if there are anything between the operations side and the malicious team.
[1660.3s] **Luke Whiteman**: And Andrew, kind of with you sitting.
[1661.7s] **Wiley Jones**: In the middle, where.
[1666.1s] **Luke Whiteman**: Are particularly relevant.
[1667.4s] **Wiley Jones**: Did Luke, was that you saying this?
[1669.9s] **Wiley Jones**: I was talking to someone about this.
[1671.4s] **Wiley Jones**: Was that you?
[1672.0s] **Wiley Jones**: That it was.
[1675.0s] **Wiley Jones**: You guys have 20 different warehouse locations or like something like that?
[1678.5s] **Wiley Jones**: Like double.
[1679.0s] **Wiley Jones**: Like pretty large amount of warehouses.
[1680.9s] **Alicia Arntson**: Yeah.
[1681.5s] **Alicia Arntson**: Somewhere between like 10, 15, something.
[1683.7s] **Alicia Arntson**: I've lost count at this point.
[1685.1s] **Alicia Arntson**: Yeah, got it.
[1686.3s] **Wiley Jones**: Are they all the same 3pl or is it different?
[1688.5s] **Alicia Arntson**: Different 3pls.
[1691.4s] **Alicia Arntson**: Some warehouses share the same 3pl, but not.
[1693.8s] **Wiley Jones**: All right.
[1694.6s] **Andrew Foong**: We have our own platform internally that connects all of them though, so all the data can come out of our own internal system.
[1702.2s] **Wiley Jones**: Nice.
[1702.6s] **Wiley Jones**: That's awesome.
[1703.8s] **Wiley Jones**: Is that going into netsuite right now?
[1706.7s] **Andrew Foong**: Is ship going to netsuite, Alicia?
[1708.4s] **Alicia Arntson**: No, nothing's going to netsuite right now.
[1710.1s] **Alicia Arntson**: There's nothing automated.
[1711.9s] **Andrew Foong**: How do you get that data then?
[1713.3s] **Andrew Foong**: Do you just go to the three PL websites and download their.
[1716.6s] **Alicia Arntson**: Well, right now ship is not 100 perfect because there's orders that aren't going through stripe.
[1722.3s] **Alicia Arntson**: So we still have old process with a mix of new ship process which we can deal with another day, Andrew.
[1727.2s] **Alicia Arntson**: But that's the reality.
[1729.5s] **Alicia Arntson**: So we basically know Bob manually pulls a report every month for us.
[1735.7s] **Alicia Arntson**: It's not even automated yet, the reporting every month.
[1738.4s] **Alicia Arntson**: So Bob creates a report, queries a report for us every month.
[1742.9s] **Alicia Arntson**: We compare it to the raw 3PL data because again, it's.
[1746.8s] **Alicia Arntson**: There's.
[1747.3s] **Alicia Arntson**: It's not perfect yet.
[1750.4s] **Alicia Arntson**: And yeah, yeah, I mean, I imagine.
[1753.7s] **Andrew Foong**: We'Ll get to that as part of.
[1756.3s] **Luke Whiteman**: The.
[1758.8s] **Andrew Foong**: Contribution margin exercise.
[1760.2s] **Andrew Foong**: Because we will need shipments, right?
[1763.5s] **Alicia Arntson**: Yeah, yeah, we will still have.
[1766.6s] **Alicia Arntson**: We'll still have to figure out and get everything into Stripe and not have the shipments that are just going through three PLs that aren't in Ship.
[1774.6s] **Alicia Arntson**: But yes, eventually, I mean, ideally for that, what will happen is those shipments will feed directly into Leapfin because that's our order to cash management today.
[1784.6s] **Alicia Arntson**: They'll feed to leapfin.
[1786.3s] **Alicia Arntson**: Once that Leapfin captures them as delivered, then that drives the revrec.
[1792.3s] **Alicia Arntson**: But then it's the missing.
[1794.1s] **Alicia Arntson**: Then that.
[1794.6s] **Alicia Arntson**: Then the connection becomes, okay, leapfin order to cogs.
[1800.9s] **Luke Whiteman**: It's a little bit like we actually.
[1802.5s] **Luke Whiteman**: We actually made out it made a diagram for this because we were all talking about this internally and kind of wanted to.
[1811.2s] **Luke Whiteman**: It's kind of like, I think.
[1814.9s] **Luke Whiteman**: Can you guys see this?
[1818.0s] **Luke Whiteman**: Yeah.
[1818.4s] **Luke Whiteman**: This is kind of how we were imagining.
[1820.8s] **Luke Whiteman**: A lot of this flows, right?
[1821.8s] **Luke Whiteman**: Like you have this push to Leapfin and then to NetSuite.
[1824.8s] **Luke Whiteman**: But a lot of the value comes as your ability to push out to all your procurement kind of organization across all the different suppliers and then link that back to the 3ths as the product actually moves there.
[1835.2s] **Andrew Foong**: Why are you pushing out to the 3ths and.
[1838.0s] **Andrew Foong**: Sorry.
[1838.3s] **Andrew Foong**: To the manufacturers?
[1840.5s] **Luke Whiteman**: Yeah, so this is like the actual procurement process.
[1842.6s] **Luke Whiteman**: So this would just be.
[1843.3s] **Andrew Foong**: Oh, I see.
[1844.3s] **Luke Whiteman**: They go out to all of your different three PLs, your suppliers.
[1850.6s] **Andrew Foong**: No.
[1855.0s] **Alicia Arntson**: Yeah, yeah.
[1856.2s] **Wiley Jones**: Pretty.
[1856.5s] **Wiley Jones**: Pretty normal.
[1858.3s] **Wiley Jones**: Not.
[1858.6s] **Wiley Jones**: Yeah, nothing crazy.
[1861.0s] **Alicia Arntson**: I mean it's particularly like, you know, techn.
[1864.4s] **Alicia Arntson**: Well, in the like in an accounting world, none of it's like technically complex.
[1869.5s] **Alicia Arntson**: Right.
[1869.8s] **Alicia Arntson**: It's all in the data and the engineering and the, you know, connection of systems and things like that.
[1877.6s] **Alicia Arntson**: So yeah, it just gets challenging for us obviously because every different, every different tool, you know, tells us different things and every different Google sheet has to be checked against the other.
[1890.5s] **Alicia Arntson**: And so that's just the world we live in today.
[1896.4s] **Alicia Arntson**: Yeah, yeah.
[1897.5s] **Luke Whiteman**: I mean it makes sense.
[1898.1s] **Luke Whiteman**: I mean to your point, Alicia, like these are, these are problems that every business faces.
[1903.7s] **Wiley Jones**: Basis for.
[1904.0s] **Andrew Foong**: Sure.
[1904.1s] **Luke Whiteman**: Especially at your scale and with managing a variety of sub assembly suppliers and actual 3 PLs and the data aggregation layer is challenging and high value in delivering you clean data.
[1920.1s] **Alicia Arntson**: Yeah.
[1924.6s] **Alicia Arntson**: I mean Andrew, maybe what makes sense is that I think maybe as we go along on the CM side, starting to then figure out where DOS fits into that because I was even saying like you and I haven't really, you know, connected on it just because it hasn't really become a.
[1940.8s] **Alicia Arntson**: It's only just recently become a priority for the CM all the way down.
[1944.8s] **Alicia Arntson**: So like even you and I haven't talked specifics on it to.
[1948.1s] **Andrew Foong**: Yeah.
[1949.1s] **Alicia Arntson**: To fully align of like what does the roadmap look like?
[1951.8s] **Alicia Arntson**: I mean Obviously you said Q3, but I think that's aggressive from what I know, I'm an optimist.
[1960.0s] **Andrew Foong**: You have to be.
[1961.8s] **Andrew Foong**: Yeah.
[1962.1s] **Andrew Foong**: I feel like I've really only talked with people about how to get you the data in the same format that you get it in today without them needing to do a bunch of manual processes, but not necessarily upgrading their processes to make them more robust or automated.
[1981.2s] **Andrew Foong**: Or automated.
[1982.5s] **Andrew Foong**: Like, like what we're, what we're still going to do is anytime there's a new SKU from the factory to the warehouse, Jackie updates a Google Sheet and we just look in that folder for new Google Sheets that are already snapshotted and then we pull that in and we use that SKU mapping to figure out how to break down the Flex port shipment data and customs invoices into the right pieces for the, The Inbound calculations.
[2017.9s] **Andrew Foong**: And so like, none of that has been.
[2021.2s] **Andrew Foong**: None of that process has been refreshed or fixed.
[2025.2s] **Andrew Foong**: It's really just removing Nick from the equation so he doesn't have to do it.
[2029.1s] **Andrew Foong**: If, I mean, I could see like an area this might be interesting is like, instead of Jackie having to maintain that sheet, is there a way for us to have that be in DOS or like, I mean, Jackie mentioned he's been maintaining the sheet for 10 years.
[2042.5s] **Andrew Foong**: So I feel like there's probably a lot of stuff he's doing in there.
[2049.0s] **Andrew Foong**: Yeah, that's.
[2050.1s] **Alicia Arntson**: In theory, you have like sku.
[2051.8s] **Alicia Arntson**: Sorry, Luke, I was just going to say, but like, you know, when we were, when we did have netsuite set up, like, usually there's like a new SKU setup approval flow, right?
[2062.4s] **Alicia Arntson**: Like, I don't know exactly how DOS works, right?
[2064.3s] **Alicia Arntson**: But like whatever triggers it, whether it be, you know, like what we were talking about in NetSuite is that like accounting would have a flow where like someone says, hey, we need this new SKU set up.
[2075.4s] **Alicia Arntson**: Accounting makes sure all the appropriate fields are Mac.
[2078.3s] **Alicia Arntson**: Then it flows to someone else who, you know, needs to put whatever other inputs and then it flows to, you know, Stripe or wherever else.
[2086.8s] **Alicia Arntson**: You know, we had issues where the opposite was happening, where people were just randomly putting stuff in Stripe and it was going all over the place in netsuite and messing everything up.
[2096.2s] **Alicia Arntson**: But like, in theory, there should be a process flow for everything that ideally has key fields for accounting and all the other like departments that need it.
[2106.9s] **Alicia Arntson**: And then that kicks off and goes to all relevant systems versus Jackie updating a Google sheet.
[2112.4s] **Alicia Arntson**: And then Nick Baker probably has another Google sheet that he maintains and someone else probably has 18 other Google Sheets with the same information, right?
[2119.3s] **Alicia Arntson**: So that's the benefit of sort of like starting to consolidate this and then feeding out into like feeder systems is how I sort of think about it.
[2128.9s] **Luke Whiteman**: We find usually that, you know, especially at a certain size, customers want and need some degree of structure to create net new and insert data into the system.
[2140.1s] **Luke Whiteman**: Right?
[2140.5s] **Luke Whiteman**: That's not.
[2141.4s] **Luke Whiteman**: And so that looks like, you know, just a simple kind of primitive of a form or a table in dos.
[2146.5s] **Luke Whiteman**: And many systems do this, but being able to provide a configurable and replicable structure for people to insert new data into the system.
[2156.6s] **Luke Whiteman**: Whether that's a system inserting new data or an actual person inserting your data is usually really critical.
[2161.8s] **Luke Whiteman**: And just like Google Sheets and Excel works really well because you can compose the schema of what you are doing.
[2170.1s] **Wiley Jones**: Exactly.
[2170.6s] **Luke Whiteman**: To meet your needs.
[2171.4s] **Luke Whiteman**: And that is much why we have kind of architected dos the way we have, so that you can maintain that kind of operating model, but you get the stability of an actual database that doesn't allow things to be broken or have five people with their own versions of the sheet and that sort of stuff.
[2186.4s] **Luke Whiteman**: And just cleaning a lot of that up usually helps solve a lot of these problems.
[2190.3s] **Alicia Arntson**: Well, I'll give you an example, Andrew.
[2192.0s] **Alicia Arntson**: A mess we ran into, you know, that was organizationally self inflicted, not intentional by any one person.
[2199.1s] **Alicia Arntson**: But like we originally launched Pod5 with all bundles and then like within a week or something we, we changed it.
[2206.4s] **Alicia Arntson**: Offered some SKUs that just said blanket and base.
[2209.2s] **Alicia Arntson**: Well, guess what?
[2209.9s] **Alicia Arntson**: No one told accounting that we changed SKUs and only started offering blanket and base.
[2214.6s] **Alicia Arntson**: Called just blanket and base.
[2216.1s] **Alicia Arntson**: And guess what?
[2216.7s] **Alicia Arntson**: Leapfin didn't get updated because no one knew that that happened until it was too late.
[2222.1s] **Alicia Arntson**: And let me tell you, may was an S show on the accounting side because it was just like again.
[2227.2s] **Alicia Arntson**: But again, those things can be avoided if there's a process that says here is a new item flow, everyone who needs to know knows or it updates all the appropriate systems through an integrated approach.
[2241.0s] **Alicia Arntson**: Right, that's, that's the piece.
[2242.8s] **Alicia Arntson**: Is this like integrated communication flow that's today not happening manually via like people telling each other or something?
[2250.7s] **Alicia Arntson**: Right.
[2251.2s] **Alicia Arntson**: So that's just like an example, a small example, but it was very impactful from an accounting side I can tell you.
[2257.0s] **Andrew Foong**: So I can imagine.
[2259.5s] **Andrew Foong**: I almost feel like what might be helpful is now that I'm starting to work on data, I've only been here for like on data for like three and a half weeks so far.
[2271.3s] **Andrew Foong**: It's, it's probably to understand what your flows look like, Alicia, because I feel like you mentioning that just now was kind of like eye opening to me because before I was like be super transparent.
[2287.5s] **Andrew Foong**: I'm not sure I see the true value of the system yet.
[2290.0s] **Andrew Foong**: It's like we can pull all the data, we can put it together for you.
[2292.8s] **Andrew Foong**: But if there's other systems that you're using that also depend on this, that are outside of the data flow that we're managing and that's still not solved, then you're still going to have a bad time.
[2302.9s] **Andrew Foong**: And so maybe that I understand more about like where you see value in this.
[2312.7s] **Alicia Arntson**: So we're just in a system, right?
[2315.0s] **Alicia Arntson**: Like obviously like I'm, I personally am sort of system agnostic.
[2319.7s] **Alicia Arntson**: I don't personally, I mean, I feel.
[2321.5s] **Andrew Foong**: Like you're the system today because you're the one managing the process.
[2325.3s] **Alicia Arntson**: We're probably the cog in the system too because it takes us forever to process the manual data.
[2330.3s] **Andrew Foong**: But yeah.
[2333.3s] **Wiley Jones**: Yeah.
[2333.9s] **Andrew Foong**: So maybe I could grab, we could grab some time, Alicia and.
[2336.6s] **Andrew Foong**: Yeah, yeah, I'd like to understand what that is.
[2339.2s] **Andrew Foong**: Unless dos, you also do process mapping as well.
[2344.8s] **Wiley Jones**: It's definitely.
[2345.6s] **Wiley Jones**: You can see the.
[2346.5s] **Wiley Jones**: I think you probably saw the diagram that Luke had that was the like lo fi version of this show.
[2353.9s] **Wiley Jones**: One of the really unhinged ones in the customer whiteboard.
[2358.2s] **Wiley Jones**: Oh wait, let me see.
[2360.2s] **Wiley Jones**: Actually, I have it open a few switching things here.
[2364.7s] **Wiley Jones**: Here's a very unhinged looking example.
[2369.4s] **Wiley Jones**: This is literally what we spend all of our time doing.
[2373.4s] **Wiley Jones**: It turns out that almost the entire job is doing this and almost nothing else matters.
[2380.1s] **Wiley Jones**: Once you get this right, then everything just flows.
[2384.9s] **Wiley Jones**: This is where we spend a ton of time with our customers.
[2389.2s] **Wiley Jones**: And I think the big picture is like mostly with this.
[2394.0s] **Wiley Jones**: The best way to describe, I think what Alicia's experiencing is that.
[2400.9s] **Wiley Jones**: And Andrew, you come from a like software engineering background, right?
[2405.1s] **Wiley Jones**: You've been like a software engineer a handful of companies.
[2407.2s] **Wiley Jones**: Am I.
[2407.8s] **Wiley Jones**: Is that correct?
[2409.2s] **Andrew Foong**: Yeah, close enough.
[2412.2s] **Wiley Jones**: A lot of times the big thing is that I feel like me being someone who worked on hardware and software, I can appreciate that the ability to control a real world process without a hard coded piece of software for someone who's in OPS or accounting process enforcement is actually the main thing that this does.
[2435.0s] **Wiley Jones**: And process enforcement drives data model quality as opposed to the other way around.
[2440.0s] **Wiley Jones**: And like, so in this scenario, having a system would prevent people from putting SKUs in.
[2444.7s] **Wiley Jones**: That would create like, you know, some sort of basically borderline nullish conditions in the accounting structure.
[2451.9s] **Wiley Jones**: And that's basically, you can imagine the exact same thing in the procurement side, inventory side.
[2458.6s] **Wiley Jones**: All about process enforcement.
[2460.7s] **Andrew Foong**: I definitely see that now.
[2462.9s] **Andrew Foong**: So I guess like, yeah, I agree.
[2466.3s] **Andrew Foong**: I like if we were to work together, right.
[2472.2s] **Andrew Foong**: I feel like process mapping is one part of it and then like process implementation is the other side of it.
[2480.6s] **Andrew Foong**: Like when you work with customers, how do you know you're not wasting your time on the process mapping side before you get to the process implementation side?
[2489.2s] **Andrew Foong**: Because like, you know what I would hate is we do all this process mapping and then we start using the tool and then we're like not sure if this tool is really working for us.
[2497.3s] **Andrew Foong**: And then like, you know, you've wasted a bunch of time.
[2500.2s] **Andrew Foong**: We get a lot of value of the process mapping for sure.
[2502.3s] **Andrew Foong**: Just to be fully Transparent.
[2504.0s] **Andrew Foong**: But like, like yeah, I think it's.
[2507.6s] **Wiley Jones**: Mostly it comes down to it's, it's honestly just like building any engineered like large scale system is like you do, you try to avoid requirements engineering.
[2517.5s] **Wiley Jones**: You do like this Pareto efficient thing where you like, you go direct to the source data as fast as humanly possible.
[2523.9s] **Wiley Jones**: And like we just sit there and like look through all the data and try to play Tetris with it and then map out the emergent properties that are important to the right stakeholders at the right point in time and then layer that over the broader business context which is like exactly you described at the beginning, which is like, hey, we have this NetSuite renewal date, we need to decide like that we.
[2543.0s] **Wiley Jones**: Okay, there's our shot clock.
[2544.4s] **Wiley Jones**: Like you know, there needs to be a path charted between now and then for you guys as an organization we don't have a, you know, a stick in the game on like whether or not a company continues to use NetSuite because we can be a great partner regardless.
[2559.4s] **Wiley Jones**: Let's make something that works for the business, map out a process that makes sense to the right stakeholders and start driving it piece by piece.
[2564.8s] **Wiley Jones**: We don't have to go through and design like 50, 100 pages of docs.
[2568.8s] **Wiley Jones**: It's just like 5 to 10 big picture conceptual diagrams.
[2573.1s] **Wiley Jones**: The same way that you would write, you know, a high level PRD for something and then yeah, you uncover a lot of stuff when you're in the weeds actually doing the implementation.
[2581.1s] **Wiley Jones**: But you it's directionally correct then.
[2584.4s] **Luke Whiteman**: Yeah, and there's probably two really key components there which are one, most of the folks on the team here are ex operators or have operational backgrounds and so they actually have a high degree of context on bridging the gap between the process mapping and data modeling and what operators actually do on the floor.
[2601.9s] **Luke Whiteman**: And we spend a lot of time with the customer in the implementation.
[2605.3s] **Luke Whiteman**: Like when I say a lot of time I'm like, it's not taking a lot of time.
[2607.9s] **Luke Whiteman**: It's just like we're directly in Slack with them going back and forth like really mapping from process and data map to actual what happens on the shop floor with each user.
[2618.4s] **Luke Whiteman**: But the real magic here, Andrew, is that because the system is totally composable as we move down the entire implementation funnel and you get to the point where you're in UAT and you're testing things with the actual operator is going to be doing these things and they point out like, oh, this is 80% great, but there's this 10% here where that's not quite exactly how we want to do things or we'd like to make this enhancement.
[2643.2s] **Luke Whiteman**: It's usually just a few click of a button for us and we're like, okay, we've added that to the schema and now we're tracking that.
[2648.2s] **Luke Whiteman**: And that allows you to go to the quickly to the 80% and then close the gap on the final 20% without involving engineering and having these long timelines.
[2658.7s] **Alicia Arntson**: Yeah, I mean, I think one thing we've learned, if anything, is that the design is critical because we learned a lot of lessons in the netsuite mess.
[2667.3s] **Alicia Arntson**: We ended up with and became clear that not enough time and there was not a good understanding from our partners of the details that that were super critical.
[2680.2s] **Alicia Arntson**: So, yeah, definitely agree that we need to spend a lot of time in the flows and the designs and the nitty gritty nuances of how people, people and like people at eight sleep do things.
[2693.2s] **Wiley Jones**: Yeah, yeah, yeah, yep.
[2696.6s] **Wiley Jones**: And I think honestly, as a, like a kind of like a final bookend on this, because I know we're low over time, is like our really only major directive is to go spelunking, find the problems, synthesize them, map them onto our patterns, and those patterns are usually modules in our system.
[2718.0s] **Wiley Jones**: And then we help our customers get up and running and actually getting value out of the system.
[2723.4s] **Wiley Jones**: We're pretty unopinionated about precisely exactly what that means.
[2728.5s] **Wiley Jones**: You know, and like when people come to us and they go, oh, you know, well, you know, I was used to a NetSuite sow where they gave me like 80 hours of consulting time and I'm like, yeah, that's not.
[2737.7s] **Wiley Jones**: We're a startup company.
[2738.6s] **Wiley Jones**: That's not us.
[2739.2s] **Wiley Jones**: That's not how we operate.
[2741.2s] **Wiley Jones**: So it's usually something that we work through directly with our partners.
[2745.4s] **Andrew Foong**: It's.
[2745.8s] **Wiley Jones**: We look at it honestly as a technology partnership more than anything else.
[2749.3s] **Wiley Jones**: So that's it.
[2751.6s] **Wiley Jones**: But yeah, thanks for the time, guys.
[2752.8s] **Wiley Jones**: We really appreciate it.
[2754.0s] **Andrew Foong**: Definitely really appreciate it.
[2755.8s] **Wiley Jones**: Yeah.
[2756.1s] **Andrew Foong**: All right.
[2757.0s] **Alicia Arntson**: Andrew and I, I think we'll sink further in the next couple of weeks and then I think can then start to kind of maybe figure out, you know what.
[2766.2s] **Andrew Foong**: I feel like it's like picking a use case that makes sense as like a pilot probably makes the most sense.
[2773.3s] **Andrew Foong**: Totally.
[2773.9s] **Wiley Jones**: Yeah, I, I agree with that entirely.
[2776.7s] **Wiley Jones**: If you guys can think of like a data platform and integrations and business logic, like data structured problem that would be good for something like this, we will happily go for a ride along through the existing systems with you guys and figure out how to configure it on our side.
[2793.5s] **Wiley Jones**: That'd be awesome.
[2796.3s] **Andrew Foong**: Cool.
[2796.7s] **Wiley Jones**: Okay, awesome.
[2797.6s] **Alicia Arntson**: Thank you all.
[2798.6s] **Luke Whiteman**: Yep.
[2799.0s] **Wiley Jones**: Appreciate it.
[2799.4s] **Wiley Jones**: Talk soon.
[2801.6s] **Andrew Foong**: Thanks, Andrew.
