# Eight Sleep Demand Planning & IMS Demo — Maddie Rouse

_Date: 2025-08-19T16:00:00.000Z_

## Speakers
- Luke Whiteman (id: 0)
- Maddie Rouse (id: 1)
- Nick Baker (id: 2)

## Transcript

[0.2s] **Luke Whiteman**: Sa.
[36.2s] **Maddie Rouse**: Hey, Nick.
[37.3s] **Maddie Rouse**: Hey.
[64.2s] **Maddie Rouse**: How's it going?
[67.8s] **Maddie Rouse**: The usual?
[69.6s] **Nick Baker**: Yep.
[70.6s] **Nick Baker**: Every day is the same except the ones that are worse.
[79.0s] **Maddie Rouse**: Good one.
[86.4s] **Maddie Rouse**: Okay, well, this should hopefully just be a good intro to see what this tool actually looks like because.
[97.7s] **Luke Whiteman**: Yeah.
[127.6s] **Nick Baker**: Did you get any clarity on the metric stuff, like deliverables for this week, like specifically, I guess, in stock percentage?
[136.0s] **Maddie Rouse**: Yeah.
[136.7s] **Maddie Rouse**: So, yeah, I probably need to talk about that.
[141.9s] **Maddie Rouse**: So I explained it to Joe and he asked if there's any way we could get like a 8020 on it.
[149.6s] **Maddie Rouse**: I know.
[150.8s] **Maddie Rouse**: So.
[152.3s] **Maddie Rouse**: Hey, Luke.
[153.6s] **Luke Whiteman**: Howdy.
[154.2s] **Luke Whiteman**: How's it?
[155.6s] **Maddie Rouse**: Good.
[155.8s] **Maddie Rouse**: How are you?
[158.1s] **Luke Whiteman**: I'm doing pretty well.
[159.4s] **Maddie Rouse**: Yeah.
[161.2s] **Maddie Rouse**: Great, great.
[162.4s] **Luke Whiteman**: Congratulations, by the way.
[165.1s] **Maddie Rouse**: Oh, thank you.
[165.8s] **Maddie Rouse**: On the announcement today.
[168.7s] **Maddie Rouse**: Thank you.
[170.2s] **Luke Whiteman**: No, in all seriousness, I know actually how much work goes into that and how much change it brings across the business, so I'm sure it's a wild ride that's just sort of starting, but.
[182.2s] **Luke Whiteman**: Very cool.
[183.0s] **Maddie Rouse**: Yes, exactly.
[183.9s] **Maddie Rouse**: Thank you.
[187.2s] **Luke Whiteman**: All right, well, Nick.
[188.7s] **Maddie Rouse**: Right, okay, great.
[191.0s] **Luke Whiteman**: Hey, Nick, how's it going?
[192.3s] **Nick Baker**: I'm doing all right.
[193.1s] **Nick Baker**: How are you?
[194.7s] **Luke Whiteman**: Yeah, we went through a lot of the planning work ASN shipment stuff that Nick has done, so.
[201.5s] **Luke Whiteman**: Great.
[203.4s] **Maddie Rouse**: Cool.
[203.8s] **Luke Whiteman**: Well, yeah, I know we wanted to.
[206.4s] **Luke Whiteman**: We've obviously been talking to a bunch of other folks and kind of going around all the different parts processes, but there's kind of like three big things happening here as we look at the overall system.
[216.5s] **Luke Whiteman**: One is we have to implement this unified data model that allows us to actually kind of track data from the full end of the spectrum of the production lifestyle all the way through to finance and accounting.
[229.1s] **Luke Whiteman**: And that's like a big part of what's being built out right now.
[231.7s] **Luke Whiteman**: There's the actual contribution margin calculations and writing all that to Netsuite.
[236.0s] **Luke Whiteman**: And then we know there's the work that you have been doing, Nick, and all of the demand planning kind of inventory management side of things.
[242.2s] **Luke Whiteman**: There's.
[242.7s] **Luke Whiteman**: There's a lot more beyond that, but those are the three kind of initial focus areas.
[246.9s] **Luke Whiteman**: So what I would like to get out of today is one, I would just like to hear more from both of you on, like, how is demand planning functioning today?
[256.5s] **Luke Whiteman**: Internally, how would you like it to function?
[259.3s] **Luke Whiteman**: Where are the gaps?
[260.9s] **Luke Whiteman**: And then I can walk you through an existing implementation of demand planning for one of our other E Commerce customers.
[267.9s] **Luke Whiteman**: Sound good?
[269.7s] **Maddie Rouse**: Great.
[270.4s] **Luke Whiteman**: Yeah.
[271.4s] **Luke Whiteman**: Cool.
[273.0s] **Luke Whiteman**: Nice.
[273.4s] **Luke Whiteman**: Well, to start.
[274.1s] **Luke Whiteman**: Yeah.
[274.3s] **Luke Whiteman**: I mean, just why don't you guys tell me a little bit about how it's working today and maybe where some of the pain points are.
[281.0s] **Maddie Rouse**: Nick, do you want to jump in?
[283.0s] **Nick Baker**: Sure.
[283.7s] **Nick Baker**: I mean, so right now, demand planning is largely driven by our finance group.
[292.1s] **Luke Whiteman**: Okay.
[292.5s] **Nick Baker**: By like fpa.
[294.3s] **Nick Baker**: So they're basically putting together revenue forecasts that are being translated into unit forecasts based on, I guess, sort of initially, like the first layer is like their assumed kind of product mix.
[316.7s] **Nick Baker**: And then usually in reviewing actuals, I then kind of communicate back upstream, like, hey, actually we're seeing higher attach rates on these products.
[327.4s] **Nick Baker**: Or we're seeing, you know, like, basically the mix.
[331.2s] **Nick Baker**: Here's what we're seeing wrong with what you're forecasting in the mix, essentially.
[334.8s] **Luke Whiteman**: So someone top down for now, where they define a revenue number, translate that to units, you kind of push back or pull in different areas where it makes sense.
[344.1s] **Nick Baker**: Exactly, exactly.
[345.3s] **Nick Baker**: So, yeah.
[346.4s] **Nick Baker**: So then from there we reach an alignment on what our sort of new plan of record looking ahead will be.
[356.0s] **Nick Baker**: Then I make adjustments to our production plan accordingly.
[359.7s] **Nick Baker**: Those plans get sent to the team in China, the team that manages procurement and manufacturing.
[365.8s] **Nick Baker**: And basically, I guess from there, just to bring it to completion, they put together basically outbound factory shipping plans from our cms.
[379.8s] **Nick Baker**: And then I handle booking all the freight and everything.
[382.5s] **Nick Baker**: And basically from finished goods through to arrival at our various three PLs, doing receipt reconciliation.
[392.6s] **Nick Baker**: And that's basically how we close the loop there.
[395.1s] **Luke Whiteman**: Yep, yep.
[395.9s] **Luke Whiteman**: Makes sense.
[397.8s] **Luke Whiteman**: What are you.
[399.1s] **Luke Whiteman**: What are y' all planning on doing going forward?
[402.1s] **Luke Whiteman**: Like, do you.
[402.7s] **Luke Whiteman**: Do you see this as a process that's still primarily driven by FPA and finance, or is it something that you two are trying to, you know, have a little bit more kind of autonomy around?
[413.1s] **Luke Whiteman**: Is there any.
[413.8s] **Luke Whiteman**: Are there any organizational plans around this?
[417.5s] **Nick Baker**: Maybe I'll defer to you, Maddie.
[421.0s] **Maddie Rouse**: I would say our.
[422.2s] **Maddie Rouse**: Our top priority in bettering the planning, planning process right now is bringing on a system to automate a lot of what Nick is doing.
[434.4s] **Maddie Rouse**: Like, to even get to a point where we can strategically, like, make better decisions on optimizing inventory.
[442.6s] **Maddie Rouse**: It's taking Nick, you know, half of his week to do that.
[446.9s] **Maddie Rouse**: So we're just behind the ball and being able to even think about the next step.
[451.8s] **Maddie Rouse**: So, yeah, in terms of getting a tool or some kind of automation to take those steps off of him, that's our top priority for kind of the next step in bettering the process.
[464.3s] **Maddie Rouse**: Also try, I mean, in terms of, like, working with finance and on the demand forecast and that front, trying to collaborate more closely with them and get them on a more predictable cadence in how we're getting that information, because that is kind of from what I've learned to like Ad hoc right now.
[486.6s] **Maddie Rouse**: So.
[487.3s] **Maddie Rouse**: Yeah.
[487.7s] **Maddie Rouse**: Trying to put more processes in place to be more consistent and then also automate a lot of this that's doing to take that manual touch off of it.
[497.5s] **Luke Whiteman**: Yep, yep.
[499.1s] **Nick Baker**: And just to kind of add to that, I think in terms of what Maddie is talking about, in terms of automating processes that right now are taking up a lot of my time.
[508.2s] **Nick Baker**: A lot of it is sort of analyzing forecast accuracy, analyzing things like in stock percentage and identity, so identifying those specific kind of metrics where comparing our actuals to our forecast, looking at metrics in terms of accuracy.
[527.5s] **Nick Baker**: And it'd be great, you know, the more metrics we have visibility on whether that's, you know, absolute percentage error or.
[535.0s] **Luke Whiteman**: You know.
[537.7s] **Nick Baker**: Mean forecast error, things like that.
[540.2s] **Nick Baker**: You know, if we could kind of toggle between different metrics to show, like, here's where we're off in units, here's where off in percentage, here's kind of like the absolute range of how we're.
[548.1s] **Nick Baker**: How far we're off these things then can easily be sort of more easily.
[553.1s] **Nick Baker**: Right now, again, everything's being calculated very manually.
[556.2s] **Luke Whiteman**: Yeah.
[557.3s] **Nick Baker**: And so I can send that data upstream, but to get the data is like a pretty significant pain point for me right now.
[566.0s] **Nick Baker**: And just the reality of our organizational structure is it is like a relatively small percentage of how I spend my overall time.
[578.9s] **Nick Baker**: So, like, even though it does take up a lot of time, there's still like a ton of other things I have to deal with as well.
[585.0s] **Nick Baker**: So anything we can do to simplify and automate those metric analyses would be incredibly helpful.
[593.8s] **Luke Whiteman**: Yep.
[594.4s] **Luke Whiteman**: Yep.
[594.8s] **Luke Whiteman**: Okay, this makes sense.
[596.1s] **Luke Whiteman**: So it's basically like, let's get all the right data into one place so that it's accessible.
[602.1s] **Luke Whiteman**: Let's automate the manual work that you are doing so you don't have to just be like, moving a bunch of data around and creating all these plans and.
[609.8s] **Luke Whiteman**: And then let's start layering in the actual, like, additional metrics and intelligence so that you can actually make better decisions that seem like the right kind of sequencing of those things.
[620.6s] **Luke Whiteman**: Yeah.
[621.0s] **Luke Whiteman**: So, yeah.
[622.1s] **Luke Whiteman**: Okay, cool.
[624.9s] **Luke Whiteman**: Thanks.
[625.2s] **Luke Whiteman**: Well, that sounds good.
[626.0s] **Luke Whiteman**: Let me just.
[626.5s] **Luke Whiteman**: I'm just going to jump into the product and walk you around.
[630.6s] **Luke Whiteman**: This is.
[631.1s] **Luke Whiteman**: I mean, I think you guys are getting a general feel for how dos is built here, but everything is incredibly composable.
[639.3s] **Luke Whiteman**: And so a lot of this is about understanding kind of your specific needs and use cases.
[643.5s] **Luke Whiteman**: Nick, a lot of that is on the metrics.
[646.0s] **Luke Whiteman**: Right.
[646.2s] **Luke Whiteman**: Like, usually in demand planning, there are a ton of Metrics that are really critical, right?
[649.4s] **Luke Whiteman**: You want to look at your out of stock percentage rates and you know, your sell through and velocity and lead time and all that.
[655.5s] **Luke Whiteman**: And so all of that can be totally compiled into the product.
[658.4s] **Luke Whiteman**: Not like engineering work we need to go do.
[660.2s] **Luke Whiteman**: We just need to build those calculations into a table.
[662.6s] **Luke Whiteman**: And so that would come as we like scope out what you want to look at.
[666.0s] **Luke Whiteman**: But what I'll jump into here is just this is the existing customer who's using demand planning in their own kind of configuration of all of this.
[675.7s] **Luke Whiteman**: And yeah, we can talk about how this would look a little different for you guys if there's different elements that are important.
[691.4s] **Luke Whiteman**: Okay, cool.
[692.6s] **Luke Whiteman**: So yeah, the way we usually organize this, right, so this is like kind of the main dos.
[699.1s] **Luke Whiteman**: We usually break things into these different kind of components, like focal areas of the product.
[704.5s] **Luke Whiteman**: It's all accessible, but we can lock down different elements depending on like what teams and users want to do things.
[709.8s] **Luke Whiteman**: So this is like their overall business where they're looking at a lot like trata catalog, even 40.
[714.0s] **Luke Whiteman**: Then they kind of jump into their demand planning sort of workstation area.
[718.6s] **Luke Whiteman**: And basically the way this works is it's really simple, right?
[722.0s] **Luke Whiteman**: And this is how they want this implemented because they don't need like an incredibly technically robust solution.
[726.6s] **Luke Whiteman**: They're saying we have basically three main components of work that we do here.
[731.6s] **Luke Whiteman**: We take all of our staging data, which is really just forecast information that they're also getting upstream from like a finance and accounting team.
[740.3s] **Luke Whiteman**: We create, we scratch pad that.
[743.1s] **Luke Whiteman**: So we put this into a workspace where you can really modify it and tweak things and move them up and down.
[748.0s] **Luke Whiteman**: This is what you're talking about on that unit forecast.
[750.6s] **Luke Whiteman**: And then that translates into an actual demand plan that's based on the lead times and your waste of COVID and all that.
[756.3s] **Nick Baker**: So I'll walk you through that a bit.
[757.5s] **Luke Whiteman**: But everything starts here really.
[760.4s] **Luke Whiteman**: This data is either uploaded via a form or it's pulled from the actual historical sales data.
[767.4s] **Luke Whiteman**: And so we have all of their orders in here and we just say, okay, we're going to apply some basic math to what we calculate as a forecasted quantity.
[778.0s] **Luke Whiteman**: And this just comes from a formula that you can define.
[780.9s] **Luke Whiteman**: It's not like some crazy advanced forecasting algorithm.
[784.2s] **Luke Whiteman**: The point is that this mirrors how a lot of teams actually do this, which is in Excel or Google Sheets.
[789.6s] **Luke Whiteman**: You want to define, here's my annual growth rate, I want to apply my seasonality curve.
[794.4s] **Luke Whiteman**: So very analogous to how you build this stuff out in Excel.
[796.8s] **Luke Whiteman**: And it gives you this forecast quantity at the SKU level broken out by period.
[800.8s] **Luke Whiteman**: And you can break it out by month or week or quarter or however kind of, however granular you want to be.
[807.3s] **Luke Whiteman**: It can be uploaded and overwritten.
[810.3s] **Luke Whiteman**: So if you have a quantity plan that comes from another team, you just upload that and then you can kind of tweak that from there.
[816.2s] **Luke Whiteman**: But this is where everything starts.
[818.0s] **Luke Whiteman**: It's quite simple.
[819.6s] **Luke Whiteman**: But, you know, we can pull in additional data just like we would in any other table within the platform.
[826.1s] **Luke Whiteman**: From here, you create an actual plan.
[829.7s] **Luke Whiteman**: And so this is where you start to define, like here are the parameters of the plan that I want to generate, right?
[835.0s] **Luke Whiteman**: So I'm going to start looking at specific.
[836.8s] **Luke Whiteman**: They like to look at things based on inventory grade.
[839.8s] **Luke Whiteman**: And then they have different weeks on hand targets set by inventory grade.
[843.8s] **Luke Whiteman**: So for their C grade inventory, their target weeks on hand is 6.
[848.5s] **Luke Whiteman**: For their A grade inventory, it's 12.
[851.1s] **Luke Whiteman**: And these grades are being calculated by our system and you can define how those are calculated.
[856.6s] **Luke Whiteman**: And then the weeks of on hand targets are also put into our system.
[860.8s] **Luke Whiteman**: So you can modify those.
[862.4s] **Luke Whiteman**: Now, like I said, they're doing things based on the SKU grade.
[865.8s] **Luke Whiteman**: But you could also just do it as a blanket, or you could do it by category or any other kind of cut of the product information.
[871.9s] **Luke Whiteman**: But you'd come in here and you'd select these, you can override them.
[876.0s] **Luke Whiteman**: The SKU specific thresholds is the same concept.
[879.6s] **Luke Whiteman**: If you wanted to come in and define a specific sku, you would select that and you would define its unique reorder quantities.
[886.2s] **Luke Whiteman**: You can select multiple and kind of add them all at once or upload a file if you have a really large catalog.
[892.0s] **Luke Whiteman**: From there, this information is submitted into the system and they would jump over to.
[899.0s] **Luke Whiteman**: I'm not actually going to submit it because it's like their real, this is their real instance.
[902.5s] **Luke Whiteman**: But you come over here to all these demand plans and this is sort of like they know that this is an iterative process.
[907.3s] **Luke Whiteman**: So they're generating all of these demand plans as they test out different kind of models or iterations.
[912.6s] **Luke Whiteman**: And then when they're ready, they say, okay, I'm going to commit these to my actual pivot tables where I'm going to view them and process this into my business.
[920.0s] **Luke Whiteman**: And so what this looks like is you have a demand plan that's been generated.
[924.7s] **Luke Whiteman**: It has all of the metrics by the skew, right?
[927.3s] **Luke Whiteman**: So you see skew, it's broken out by in this case week.
[930.0s] **Luke Whiteman**: They have their thresholds for weeks on hand and then they're pulling in their historical data and you can jump down and say, okay, cool.
[939.5s] **Luke Whiteman**: So now I'm starting to look at how much my starting quantity is, my inventory out quantity, the predicted gms.
[950.9s] **Maddie Rouse**: All.
[951.2s] **Luke Whiteman**: Of my cogs associated with this, and all of this is configurable.
[954.1s] **Luke Whiteman**: So we can come in and add.
[955.1s] **Luke Whiteman**: This is where we would add in additional data that you want to look at.
[957.7s] **Luke Whiteman**: And you can also click into like this table specifically and blow it up.
[960.3s] **Luke Whiteman**: It doesn't have to be in this compressed view, but from here then we generate all of the purchase order suggestions.
[967.9s] **Luke Whiteman**: And so again, this is kind of like a bunch of raw data, but this is saying, all right, so we have this demand plan that we've generated and we have that right here.
[976.2s] **Luke Whiteman**: But now we need to actually go out and plan the purchase orders that are associated with all of these SKUs and the system will go out and plan all those purchase orders and, and then it all gets committed here into this overarching view where you have things at the SKU level and whatever green.
[991.5s] **Luke Whiteman**: So they're looking at these weekly.
[993.8s] **Luke Whiteman**: You can collapse all of them or blow up just one.
[996.1s] **Luke Whiteman**: And you see for each SKU going across each week throughout the plan, what is my starting inventory, how much am I going to sell?
[1002.9s] **Luke Whiteman**: What is the revenue associated with that?
[1005.3s] **Luke Whiteman**: What's the current inventory that's going to be on hand at the close of that month, what are the cogs?
[1011.4s] **Luke Whiteman**: And then where is it going to end?
[1012.7s] **Luke Whiteman**: And then what is my weeks on total weeks on hand?
[1014.9s] **Luke Whiteman**: And this process is through each month.
[1017.2s] **Luke Whiteman**: And that allows you then the system to automatically say, okay, based on the lead times for each of these SKUs, here's what I actually need to order.
[1025.2s] **Luke Whiteman**: And so these represent all of the purchase orders that are going to be made for each of those SKUs in these given weeks.
[1031.4s] **Luke Whiteman**: And then the system, you know Nick, as you know we're actually going to be doing a lot of your production planning port for you.
[1037.5s] **Luke Whiteman**: So the system will generate those production, those purchase orders, it'll, it'll send those out to the right suppliers and all of that.
[1043.4s] **Luke Whiteman**: So all of that will live in dos.
[1044.7s] **Luke Whiteman**: And you, it kind of flows all the way from this initial staging table where everything's uploaded, the plan that you're reviewing, to your visualization of that full plan and then the actual orders that go out.
[1057.9s] **Luke Whiteman**: Yeah, I'll pause there.
[1058.9s] **Luke Whiteman**: That was kind of a long ramble.
[1060.1s] **Luke Whiteman**: But that's the basic Overview of this.
[1064.1s] **Maddie Rouse**: Okay.
[1065.0s] **Nick Baker**: I think the first thing that comes to mind is in regards to like actually like generating the purchase orders and whether or not that's something that's a function that we would basically take over because right now we are not doing that.
[1076.5s] **Nick Baker**: Like that is happening by the procurement team in China.
[1078.8s] **Nick Baker**: So we'd have to get some probably alignment on how we want that, what we want that process to look like.
[1083.7s] **Nick Baker**: I guess maybe instead of like issuing actual purchase orders, we basically issue like recommendations for or something like that, you know.
[1091.5s] **Luke Whiteman**: Yeah.
[1091.8s] **Luke Whiteman**: How I would recommend this, this is how they are doing it as well.
[1094.5s] **Luke Whiteman**: The system generates all of those procurement orders as drafts and then the team in China is the one that's looking at all those drafts in another table, another place of the platform and just saying like yes, accept, accept, accept or commit.
[1107.5s] **Luke Whiteman**: And then those ones actually get sent down.
[1109.3s] **Luke Whiteman**: Got it.
[1109.9s] **Nick Baker**: Okay.
[1110.7s] **Luke Whiteman**: Yeah.
[1111.1s] **Nick Baker**: I mean everything about it makes sense to me in terms of like lead times, target weeks, supply.
[1119.2s] **Nick Baker**: I guess.
[1122.6s] **Nick Baker**: So we would have to functionally like or I don't know.
[1127.7s] **Nick Baker**: Maddie, how are you envisioning this?
[1128.9s] **Nick Baker**: Would it integrate with each individual 3 PL or would.
[1132.9s] **Nick Baker**: Would we basically be pulling inventory via ship, which is in theory already integrated with these three PLs.
[1142.4s] **Maddie Rouse**: Yeah, I think like, I think it could go either way.
[1148.4s] **Maddie Rouse**: That we probably have to do some exploring of that on our side.
[1150.8s] **Maddie Rouse**: Right.
[1151.0s] **Maddie Rouse**: Of whether we consolidate the data through internal engineering and then that poll, one single poll gets pulled into dos or if we can actually connect them all.
[1162.0s] **Luke Whiteman**: Yeah, I'll go check the latest technical design stuff.
[1166.1s] **Luke Whiteman**: Matti, we've been working with Andrew on this.
[1168.4s] **Luke Whiteman**: I believe where we're at is that we are going to go out and do the integrations to all of your three pls and then if, and as you guys want to continue to build out your sort of data aggregation API layer, because I know that's part of shipt, then we potentially would just plug into SHIPT and get that data.
[1184.5s] **Luke Whiteman**: But just start.
[1185.4s] **Luke Whiteman**: I think we're going out and integrating with the three PLs directly so we would be able to pull the real time inventory information and then that's also how all of the shipments in ASN will be passed to them.
[1197.9s] **Maddie Rouse**: Great.
[1198.2s] **Maddie Rouse**: Okay.
[1198.6s] **Maddie Rouse**: And what about here?
[1201.4s] **Maddie Rouse**: I don't see like in this demand supply dashboard, like freight inbound, freight data.
[1210.4s] **Maddie Rouse**: Right.
[1210.8s] **Maddie Rouse**: So incoming inbounds and.
[1213.5s] **Luke Whiteman**: Yeah.
[1213.8s] **Luke Whiteman**: Do you want to.
[1214.4s] **Luke Whiteman**: What, what data specifically do you want to see here?
[1218.3s] **Maddie Rouse**: So like just our, in our incoming shipments from China.
[1222.2s] **Maddie Rouse**: Right.
[1222.5s] **Maddie Rouse**: Or like carried by Flexport for.
[1224.0s] **Maddie Rouse**: It would be the Carrier.
[1224.8s] **Maddie Rouse**: So connecting their API to see when something's in transit, you know, like if there's a period where it's on hold with them in China, layering that into lead times.
[1236.9s] **Maddie Rouse**: When it's in transit, when it's delivered to our first dc.
[1242.8s] **Luke Whiteman**: Yeah, yeah.
[1243.6s] **Luke Whiteman**: Based on, based on the system design and architecture that we've laid out with Andrew, we'd be able to have all that data in here.
[1248.9s] **Luke Whiteman**: So I think potentially that lives in another table or another part of the platform where you're looking at like all of your freight data.
[1255.9s] **Luke Whiteman**: But if it's helpful to look at that alongside the demand planning, that's super simple.
[1259.7s] **Luke Whiteman**: We just look up to that information and pull it in here.
[1262.4s] **Luke Whiteman**: In this case, this is like, this is still a plan.
[1265.3s] **Luke Whiteman**: So this is.
[1265.8s] **Luke Whiteman**: I haven't actually gone out and cut the orders, but if you went out and cut the orders and you could see the actual POS associated with the plan and actually go in and track them and just kind of click through to each of them if you wanted to.
[1275.2s] **Maddie Rouse**: Yeah, okay.
[1275.9s] **Maddie Rouse**: Yeah.
[1276.2s] **Maddie Rouse**: Okay.
[1276.5s] **Maddie Rouse**: So I guess this is tech, this is demand planning.
[1278.5s] **Maddie Rouse**: Is there a separate one that.
[1281.4s] **Maddie Rouse**: I know I was looking like really high level at the sow that Alicia was showing me.
[1286.7s] **Maddie Rouse**: There's a separate in, like actual inventory planning model too, right?
[1290.5s] **Luke Whiteman**: Yeah.
[1291.2s] **Maddie Rouse**: Okay.
[1292.3s] **Maddie Rouse**: Are you able to show us the difference between those two or not right now?
[1296.5s] **Luke Whiteman**: Yeah, yeah.
[1297.0s] **Luke Whiteman**: I mean, it's going to look different for, for you guys because of how we're setting things up in your system.
[1301.2s] **Luke Whiteman**: But one, what this, this customer is also tracking inventory.
[1305.5s] **Luke Whiteman**: Their implementation is a lot more simple just because of how they're doing their actual selling channel work.
[1311.5s] **Luke Whiteman**: And so.
[1313.0s] **Luke Whiteman**: But they have.
[1313.7s] **Luke Whiteman**: Yes, all inventory data is tracked right here in the system.
[1316.2s] **Luke Whiteman**: You know, it looks very simple, like a large table where we're pulling in.
[1320.0s] **Luke Whiteman**: Okay.
[1320.4s] **Luke Whiteman**: At the SKU level, we have everything that's on hand and available and committed.
[1325.0s] **Luke Whiteman**: They see a log of all the information.
[1326.7s] **Luke Whiteman**: So this is kind of like an inventory transaction log where you're able to see, here's all the adjustments that are made, here's the purchase orders that have been checked in.
[1334.1s] **Luke Whiteman**: And so we're able to pull that all the way through.
[1337.3s] **Maddie Rouse**: Okay, cool.
[1342.0s] **Maddie Rouse**: That's down to like the sku level at a 3 PL.
[1345.7s] **Maddie Rouse**: Technically then.
[1346.5s] **Luke Whiteman**: Yeah.
[1346.9s] **Luke Whiteman**: And this can, this can go as granular as you want.
[1349.1s] **Luke Whiteman**: So they're looking at things just at the SKU level because their, their locations are then kind of represented here in, in underneath each sku.
[1359.9s] **Luke Whiteman**: But if we have some customers who are like, oh, I want a dedicated SKU for each location and that sort of stuff.
[1364.7s] **Luke Whiteman**: And that's fully supported in the platform.
[1366.0s] **Luke Whiteman**: These guys have it actually pretty well cleaned up so that they're just looking at things at the SKU level.
[1371.2s] **Maddie Rouse**: Okay, cool.
[1372.0s] **Maddie Rouse**: And then this, so that you said this is more like a simpler grid view, but we could create a dashboard similar to the demand planning one.
[1380.3s] **Maddie Rouse**: Inventory specific.
[1381.7s] **Maddie Rouse**: Like essentially remaking kind of Nick's model where we're looking at, you know, inbound freight coming versus forecastory weeks of COVID Like, because that, yeah, this is, this.
[1396.7s] **Luke Whiteman**: Is how they have it set up.
[1397.7s] **Luke Whiteman**: This is totally configurable.
[1399.0s] **Luke Whiteman**: So we've gone out and built this for them.
[1400.8s] **Luke Whiteman**: And these are just kind of some simple high level metrics that they're looking at.
[1403.7s] **Luke Whiteman**: But this is what we would do for you guys as well.
[1405.8s] **Luke Whiteman**: And so we come in here and we define like, what are all the key metrics you actually want to track?
[1410.2s] **Luke Whiteman**: Do you want to see them graphically?
[1411.4s] **Luke Whiteman**: Do you want to see them as a specific number?
[1413.2s] **Luke Whiteman**: And then we pull in like, okay, here's a tabular view of the same data or some sort of similar data that you want to look at here.
[1418.9s] **Luke Whiteman**: And so we can go in and this is like incredibly simple for us to just add new things here and configure and modify this to make it really suited to your needs.
[1428.5s] **Maddie Rouse**: Okay, great, cool.
[1430.5s] **Maddie Rouse**: So it can call out like that the running low cat and it can call out exceptions.
[1434.3s] **Maddie Rouse**: Onica.
[1434.8s] **Maddie Rouse**: Here are the ones.
[1435.3s] **Luke Whiteman**: Yeah, and, and the cool thing is because, you know, because all this is, is just like calculations on an actual table, right?
[1441.7s] **Luke Whiteman**: It's really easy, right.
[1443.2s] **Luke Whiteman**: So it's just going and saying, hey, I'm inventory table.
[1445.7s] **Luke Whiteman**: Let me kind of in real time develop all these metrics.
[1448.8s] **Luke Whiteman**: This looks really complex, but it's honestly just like Excel and very easy to set up.
[1453.3s] **Luke Whiteman**: So we, we can say we can define any type of metrics you want to use.
[1456.5s] **Luke Whiteman**: Right.
[1456.8s] **Luke Whiteman**: Like some people have very unique ways that they want to look at their inventory.
[1459.7s] **Luke Whiteman**: And if your definition of overstock is specific, you know, on how you actually calculate that, then that's something that is really easy for us just to find directly in the actual calculations and tables that are being generated here.
[1473.5s] **Luke Whiteman**: And you know, live in this table.
[1476.0s] **Luke Whiteman**: And we'd say we add a new column or we'd modify one of these columns and the associated formula for that column to calculate the metric that you would want to look at.
[1484.1s] **Maddie Rouse**: Great, okay, cool.
[1487.8s] **Maddie Rouse**: And this is again like kind of, I guess chicken before the Egg a little bit, but just curious on implementation.
[1495.0s] **Maddie Rouse**: I think we had talked and I think it's in the sow too of like having the inventory planning as part of phase one, but demand planning would be part of phase two right now as it stands.
[1507.5s] **Maddie Rouse**: Right.
[1508.0s] **Maddie Rouse**: And I know like shifting priorities.
[1512.7s] **Luke Whiteman**: And the reason, the reason for that is that basically you have these things layered up, right.
[1518.2s] **Luke Whiteman**: Like finance and accounting is kind of like the end recipient of all data.
[1522.6s] **Luke Whiteman**: And so there.
[1523.4s] **Luke Whiteman**: That's usually like the last thing that's implemented.
[1526.2s] **Luke Whiteman**: The first is this unified data model, right.
[1529.0s] **Luke Whiteman**: Which is all your master data, all of the data sources.
[1532.0s] **Luke Whiteman**: And then from there you're like, okay, what's all our operational data inventory, the procurement process, all these.
[1538.0s] **Luke Whiteman**: And it's not just the data, it's the actual business processes and workloads associated with that.
[1542.7s] **Luke Whiteman**: And then you're like, okay, once we have all this, now we layer on demand planning because demand planning is downstream of all of that data and then demand planning and that feeds into fine scenario.
[1551.3s] **Luke Whiteman**: So that's how they're layered.
[1553.1s] **Luke Whiteman**: The thing to just keep in mind here is when we're talking about like phase one, phase two, we're not talking about like, oh yeah, phase two is going to be in, you know, Q2, 20, 26, sort of.
[1562.8s] **Maddie Rouse**: Yeah, yeah, I saw the time table.
[1565.7s] **Maddie Rouse**: Yeah, so that's, that's great.
[1567.2s] **Maddie Rouse**: Everything was like within what, seven months?
[1569.6s] **Maddie Rouse**: Ish or.
[1570.6s] **Maddie Rouse**: Yeah.
[1572.5s] **Maddie Rouse**: Cool.
[1572.8s] **Maddie Rouse**: And just to be clear too, I know we were talking about demand forecasting, but technically demand planning still does live within finance.
[1580.5s] **Maddie Rouse**: So like what Nick and I are primarily looking at.
[1583.8s] **Maddie Rouse**: And so yeah, love that the inventory is part of phase one right now.
[1588.7s] **Maddie Rouse**: From a time component, that's where we would be most focused right now until.
[1594.4s] **Maddie Rouse**: Unless anything with demand planning process.
[1596.6s] **Maddie Rouse**: Process changes that does slip under.
[1599.7s] **Maddie Rouse**: Yeah, like Leon and Alicia right now.
[1602.1s] **Maddie Rouse**: Or not.
[1602.7s] **Maddie Rouse**: Yeah.
[1604.8s] **Maddie Rouse**: So great.
[1605.2s] **Maddie Rouse**: Okay, well I just wanted to understand how that that flow could or would work.
[1609.9s] **Luke Whiteman**: Yeah, yeah, it's, it's what we know you and I talked about this a little, Maddie, but our thesis on demand planning in general is that most good operational teams actually don't want some like crazy advanced forecasting algorithm.
[1629.6s] **Luke Whiteman**: They just want a tool that lets them take skew and period level data input into the system, make tweaks based on their own understanding of, you know, what makes sense at the SKU level, what needs to be overridden and then the automation through towards actually planning out purchase orders based on inventory levels and lead times and like that's the core functionality.
[1649.6s] **Luke Whiteman**: The advanced forecasting stuff.
[1651.1s] **Luke Whiteman**: Like, we can get pretty advanced by just modifying the formulas that calculate this.
[1655.5s] **Luke Whiteman**: And that's super easy.
[1656.4s] **Luke Whiteman**: That'd take me like two seconds to do in the product the way that you would in Excel.
[1660.2s] **Luke Whiteman**: And then the really exciting stuff does come down the road with actual forecasting, like conversion from sales targets and all of that.
[1668.7s] **Luke Whiteman**: And that's stuff we'd want to like, test and build out with you guys.
[1672.1s] **Luke Whiteman**: That customer's not using anything like that right now, but that stuff's going to start getting layered into the product.
[1678.5s] **Maddie Rouse**: Great.
[1678.9s] **Maddie Rouse**: Okay.
[1680.0s] **Luke Whiteman**: Yeah, but generally I like, I'm very much a. I'll believe it when I see it.
[1688.2s] **Luke Whiteman**: As far as like really, really brilliant forecasting models.
[1691.4s] **Maddie Rouse**: Yeah.
[1692.2s] **Nick Baker**: As far as sort of implementing forecasting model, like, is it a matter of like, accruing enough data to, to have enough, like, basically enough of a foundation to build off of like.
[1707.3s] **Nick Baker**: Or is.
[1707.8s] **Nick Baker**: Would there be.
[1708.7s] **Nick Baker**: If we were to explore more advanced forecasting tools, would we have to then do the lift of like pulling in historical data or.
[1716.7s] **Luke Whiteman**: I mean, yeah, the historical data is an important part of it, right?
[1721.4s] **Luke Whiteman**: Like having at least a couple of years of data is very helpful for any, even a basic model, right?
[1726.7s] **Luke Whiteman**: Because like, sure, you can do a seasonality curve based on last year, but is that, you know, do you want three years?
[1731.4s] **Luke Whiteman**: Probably it'll help you be a little bit more accurate.
[1733.8s] **Luke Whiteman**: So the more data, the better.
[1735.4s] **Luke Whiteman**: We will backfill data into the system as we go through migration or implementation.
[1740.0s] **Luke Whiteman**: So however much historical data you have, once we have the data model set up and then it's pretty easy for us to bring that over so there'll be historical data in the system.
[1749.6s] **Luke Whiteman**: It basically comes down to two things.
[1751.0s] **Luke Whiteman**: It's like, do you have good and discernible data coming into the system?
[1756.1s] **Luke Whiteman**: And then what is the methodology for actually calculating this forecast and the way that these things likely are going to evolve?
[1762.6s] **Luke Whiteman**: Right now it's based on formulas in every system for the most part.
[1766.4s] **Luke Whiteman**: It turns out large language models are actually really, really good at this.
[1769.9s] **Luke Whiteman**: But no one's ready to just like hand off forecasting to some sort of AI model.
[1774.5s] **Luke Whiteman**: And so that's the flow this will take.
[1777.1s] **Luke Whiteman**: It's like, implement these really good automation processes, build formulas that make that make a lot of sense, and you're able to double click into, and then start testing into functionality that is a little bit more black box, but a lot more powerful and automated and layer those things next to each other and just get a feel for like, how accurate is this actually being where do I have concerns?
[1797.6s] **Luke Whiteman**: Fine tune that and then eventually you'll sort of hand those things off.
[1801.6s] **Luke Whiteman**: So, you know, we don't have any customers that are doing that today, nor would I recommend any customers.
[1806.2s] **Luke Whiteman**: I don't think anyone in the world is really doing that.
[1808.6s] **Luke Whiteman**: But if you want to fast forward a year, two years, I imagine that that stuff is going to start getting pretty good and we're set up to just kind of enable it as it comes into the system.
[1822.2s] **Maddie Rouse**: Great.
[1823.0s] **Luke Whiteman**: Yeah.
[1824.5s] **Luke Whiteman**: Cool.
[1826.8s] **Luke Whiteman**: Yeah.
[1827.2s] **Luke Whiteman**: Any concerns or thoughts on the demand planning stuff?
[1830.2s] **Luke Whiteman**: I mean, I know I just like whiz through that different customer implementation.
[1833.5s] **Luke Whiteman**: So yeah, we'd just like to understand like where, where you guys feel the most pain and are most concerned about the system supporting you.
[1843.9s] **Nick Baker**: I think just, I mean, in terms of where we feel the most pain, I think it's again, it's going to be kind of those, you know, making sure that we're able to pull like actual sales data to compare to the forecast and sort of react really quickly to changes.
[1862.7s] **Nick Baker**: But I think we.
[1863.9s] **Nick Baker**: What I was actually wondering about was a very like, you know.
[1870.2s] **Maddie Rouse**: Kind of.
[1870.6s] **Nick Baker**: Like a one and done thing where when we were going through the process of like uploading SKUs and things like that, like what does that look like?
[1875.5s] **Nick Baker**: Is that like a one at a time kind of plug away sort of thing.
[1879.5s] **Nick Baker**: Can we upload like a, you know, CSV or whatever?
[1882.3s] **Nick Baker**: Like how do we get, how do we migrate all of our SKUs into the system?
[1885.6s] **Nick Baker**: How do they get adjusted?
[1886.8s] **Luke Whiteman**: Yeah, I mean that's probably a bit of a larger conversation as we go through implementation, like outside of just the inventory management.
[1892.9s] **Luke Whiteman**: But the short story is we do all of that migration for you.
[1899.2s] **Luke Whiteman**: So you guys provide, you've already provided all of your sort of workbooks and all of that.
[1903.5s] **Luke Whiteman**: We'll make sure that they have full coverage across your existing notions of SKUs.
[1908.5s] **Luke Whiteman**: And I know those differ across kind of locations of the business.
[1912.0s] **Luke Whiteman**: And we will do all the data transformation work as we plug that into the system.
[1915.5s] **Luke Whiteman**: So it'll just be about you guys supplying us with access to those.
[1920.1s] **Maddie Rouse**: Great.
[1920.3s] **Maddie Rouse**: And then I know we're over two minutes in terms of like growth, adding SKUs, adding regions, those kind of things.
[1926.8s] **Maddie Rouse**: That's would just be like another data dump or something.
[1930.6s] **Maddie Rouse**: Once we're set up, it won't even.
[1932.7s] **Luke Whiteman**: Be a data dump.
[1933.6s] **Luke Whiteman**: I mean, we know that that's basically a critical part of the system because so much of your business revolves around creating these queues.
[1939.6s] **Luke Whiteman**: So it'll be built into the system Natively, meaning I'm not really positive right now.
[1944.5s] **Luke Whiteman**: Like, who on your team.
[1945.4s] **Luke Whiteman**: And this actually came up in a conversation yesterday, like, who, who on the team should be responsible for creating SKUs?
[1950.4s] **Luke Whiteman**: Like, is that the factory team?
[1951.7s] **Luke Whiteman**: Is that the production team?
[1953.1s] **Luke Whiteman**: Someone else, whoever it is, will utilize the DOS system and it'll be a built workflow and so it'll all be structured and there will be no surprises.
[1961.5s] **Luke Whiteman**: And then everything will just flow downstream from there through workflows.
[1964.9s] **Luke Whiteman**: SKU creation, factory, SKU creation, 3pl, sync, all of that.
[1968.8s] **Luke Whiteman**: So there won't be like, you guys have to pass us an Excel sheet every time you create a new sku.
[1972.9s] **Luke Whiteman**: It'll just happen in dos and it can either happen in bulk or.
[1977.3s] **Maddie Rouse**: Great.
[1977.4s] **Maddie Rouse**: And then it holds all the mastermind.
[1978.8s] **Maddie Rouse**: So what, we would have all historicals as well?
[1981.6s] **Maddie Rouse**: Like.
[1982.2s] **Maddie Rouse**: Yeah, okay, great.
[1984.3s] **Maddie Rouse**: Cool.
[1984.7s] **Maddie Rouse**: Well, I know we're over.
[1985.4s] **Maddie Rouse**: I don't want to take more of your time, but yeah, this is really helpful.
[1988.2s] **Maddie Rouse**: So thanks for walking us through it.
[1990.6s] **Maddie Rouse**: Yeah.
[1991.0s] **Luke Whiteman**: And I'll send over, I'll send over just like a brief on some of this stuff because I know it's helpful to be able like go back and be like, what are the features?
[1998.5s] **Luke Whiteman**: You know, I kind of like whipped through a demo there.
[2000.4s] **Luke Whiteman**: So I'll send over just like a two pager PDF that's like, hey, here's all the components and features.
[2005.3s] **Maddie Rouse**: That'd be great.
[2006.2s] **Luke Whiteman**: Yeah, sweet.
[2008.0s] **Maddie Rouse**: Okay, thank you so much.
[2009.3s] **Luke Whiteman**: Yeah, thanks.
[2011.3s] **Nick Baker**: Thank you.
