# Eight Sleep Nicolas Chammas Meeting Prep

_Date: 2025-10-21T22:30:00.000Z_

## Speakers
- Shaan Ahuja (id: 0)
- Sma Chu (id: 1)
- Andrew Foong (id: 2)

## Transcript

[104.3s] **Shaan Ahuja**: Hey, Small.
[107.3s] **Sma Chu**: Hey, what's up?
[109.2s] **Shaan Ahuja**: Not much.
[111.3s] **Shaan Ahuja**: I just saw the news about the pod threes and the AWS outage and how it was like getting pod threes stuck on a super hot temperature.
[123.2s] **Sma Chu**: Oh, God.
[124.8s] **Shaan Ahuja**: Yeah.
[126.8s] **Shaan Ahuja**: I hope, I hope the company is through the thick of it though now at this point.
[131.9s] **Andrew Foong**: Yeah, I feel slightly bad for the VP of engineering and our CTO who are taking the brunt of Mateo's wrath.
[142.1s] **Andrew Foong**: Yeah, but you know, as they say, never waste an incident.
[148.6s] **Andrew Foong**: And we're going to be doing a postmortem and spinning this one.
[156.2s] **Andrew Foong**: Yeah, but at least now everybody who reads the news knows what a smart mattress is.
[162.5s] **Shaan Ahuja**: And that was the Pod 3.
[164.1s] **Shaan Ahuja**: We fixed it.
[167.4s] **Andrew Foong**: Yes.
[168.7s] **Shaan Ahuja**: People don't read past the headlines.
[171.5s] **Andrew Foong**: Yeah, at least they now they know it's a pod.
[173.7s] **Andrew Foong**: I think some people still think it's a mattress, which is unfortunate, but we'll get them on the next one.
[179.0s] **Shaan Ahuja**: Yeah.
[181.3s] **Shaan Ahuja**: Cool.
[183.1s] **Shaan Ahuja**: In terms of our meeting with Nick on Thursday, one really exciting that we got this on the calendar.
[189.1s] **Shaan Ahuja**: So looking forward to it.
[190.7s] **Shaan Ahuja**: I know this is partially an update and partially a forward look into what we want to do with phase two and kind of validating efforts there and also keeping him in the loop of like the metrics behind.
[202.5s] **Shaan Ahuja**: Okay, this is how much time contribution margin took before and here's, you know this, hours saved.
[209.1s] **Shaan Ahuja**: Here's the improvement in data quality.
[211.6s] **Shaan Ahuja**: So we put together a draft.
[213.2s] **Shaan Ahuja**: I can just run through it quickly.
[216.5s] **Shaan Ahuja**: Anything that you want to make sure.
[218.6s] **Andrew Foong**: We really hit on time savings is amazing.
[222.1s] **Andrew Foong**: Also, just like the fact that we didn't have a process for this before is amazing.
[226.8s] **Andrew Foong**: I will read you what Nick said to me the other day.
[232.6s] **Andrew Foong**: Andrew, what pain point are you trying to solve with dos?
[236.8s] **Andrew Foong**: And I said, fantastic question.
[239.6s] **Andrew Foong**: We need a process platform to give us a process platform because accurate and complete data.
[244.1s] **Andrew Foong**: Phase one is catalog, which lives in Google sheets and four teams brains.
[247.6s] **Andrew Foong**: DOS unifies the process for managing catalog data, gives us one source of truth.
[251.4s] **Andrew Foong**: Next steps are inbound, which is procurement, invoice, shipment and receipt Outbound, which is customer shipment.
[258.5s] **Andrew Foong**: And then all of those get us inventory at the unit level and those get us all to demand planning, which is actually production planning.
[265.0s] **Andrew Foong**: As Matty corrected me earlier and I was like, I put a lot of thought into this.
[270.2s] **Andrew Foong**: This is the system that I would have built if I were doing my own startup based on what I learned at openstore.
[275.9s] **Andrew Foong**: And he said, great, no way we can go public with bad systems.
[281.1s] **Andrew Foong**: It was one of the biggest problems that sondered and we paid for It.
[284.5s] **Andrew Foong**: So I think thinking from that Nick hears that we can go IPO on dos.
[291.0s] **Andrew Foong**: It actually stood a lot of your investors.
[294.5s] **Andrew Foong**: So I think what we want to make him feel like is we have taken the process out of people's heads in Google sheets and saved them time as well.
[308.3s] **Andrew Foong**: But like now it is a system with rules and you can't like forget to tell somebody that skews or catalog is updated.
[317.2s] **Andrew Foong**: The time savings is secondary to that.
[319.3s] **Andrew Foong**: Very important as well.
[321.0s] **Andrew Foong**: And then three is this whole thing sets us up as a launchpad to be able to do everything else which is going to get us very accurate and complete data that is IPO ready.
[333.3s] **Shaan Ahuja**: Yeah, I mean that's a pretty compelling pitch and I know we're.
[340.4s] **Shaan Ahuja**: This is a joke that we are hiring plenty more sales VPs after the series B and there's a position with your name on it, Andrew.
[352.8s] **Shaan Ahuja**: And again I said that as a joke.
[355.2s] **Shaan Ahuja**: I know, I know you, you have too much to.
[358.4s] **Shaan Ahuja**: Yeah.
[358.8s] **Shaan Ahuja**: Take the liquidity and run.
[361.4s] **Shaan Ahuja**: Yeah.
[363.1s] **Shaan Ahuja**: But I think, I think this is aligned with that message, Andrew.
[367.4s] **Shaan Ahuja**: The only difference is that I'm really emphasizing time savings here rather than true like process rigor.
[375.3s] **Shaan Ahuja**: But agenda is just going over the goals of the project, really highlighting contribution margin, then highlighting the process pre dos, then post dos and then also path to unit level contribution margin in terms of like the demo.
[391.1s] **Shaan Ahuja**: We have screenshots and I'm going to add more color into like the specific functions and the benefits.
[397.2s] **Shaan Ahuja**: But overall like intro slide.
[399.7s] **Shaan Ahuja**: Here's the goal.
[400.9s] **Shaan Ahuja**: We want to streamline contribution margin reporting.
[403.5s] **Shaan Ahuja**: This was egregious to do prior due to you know, data living in different systems.
[408.8s] **Shaan Ahuja**: Of course processes not really existing.
[412.7s] **Shaan Ahuja**: There's many kind of root causes here, but I don't need to preach the.
[415.7s] **Andrew Foong**: Choir for this one.
[418.0s] **Andrew Foong**: I think this picture is a little busy if you'd be able to like because I think if Nick sees this he'll be like, ah, this is pretty complicated actually.
[430.6s] **Andrew Foong**: You know what, I'll hold all my comments to the end.
[432.2s] **Andrew Foong**: Let's keep going because this actually might be good that it's busy because then he knows it's very complicated and we're going to put it on rails.
[440.1s] **Shaan Ahuja**: Yeah, there's definitely a way we can show this is the process before and here's the cleanup version and dos to show complexity increasing.
[449.2s] **Shaan Ahuja**: But yeah, the necessary prerequisites to get to a streamlined contribution margin report is look, we had data across exactly like you said, data across different systems.
[461.9s] **Shaan Ahuja**: You know, there was no, there was no rules for adding new SKUs into Flexport, causing all this junk data that we had to go and reconcile and we needed to normalize the product catalog.
[473.4s] **Shaan Ahuja**: The second prerequisite is sku.
[477.9s] **Shaan Ahuja**: The SKU creation process is fragmented across different teams.
[481.7s] **Shaan Ahuja**: In order to get like a consistent catalog, we needed to streamline those communications and make those have a system and have that be automatic.
[491.1s] **Shaan Ahuja**: And then third is we have three different platforms that store product data.
[498.4s] **Shaan Ahuja**: Flexport, Stripe, Ship and then actually probably other ones that aren't even on that list right now.
[506.2s] **Shaan Ahuja**: Those data sources are fragmented and there isn't a general source of truth.
[510.9s] **Shaan Ahuja**: And that is what DOS needs to achieve in order to make sure that yes, the data in DOS is correct, but we need the transactional data from our orders and then also for shipments to match with that as well.
[524.5s] **Shaan Ahuja**: So those were the prerequisites to get to streamline contribution reporting.
[529.4s] **Shaan Ahuja**: And that is, that is the, those were, all the objectives that were hit were for phase one and prior to dos.
[541.0s] **Shaan Ahuja**: Just to illustrate the process for getting to contribution margin due to the root cause of like poor data quality across numerous systems, there was a heavy load on the data engineering team to go and reconcile, you know, reconcile all these different discrepancies.
[559.6s] **Shaan Ahuja**: SMA can speak to this directly, but there's about, and this is a number that we guesstimated here, but like 40 out, like a full workweek, maybe a little bit less spent just on reconciliation for the contribution margin report every month.
[577.0s] **Shaan Ahuja**: We can, we can discuss like how we want to tweak that number, but I want to make it also very clear that we recognize that, you know, this isn't the fault of any specific team growth hacking and you know, operational sophistication aren't, aren't initiatives that often, you know, go hand in hand.
[596.3s] **Shaan Ahuja**: And now that the company is growing and you know, really now on like a rocket ship trajectory, we need to really, you know, put our finger on the dial to the operational sophistication side.
[608.4s] **Shaan Ahuja**: So that being said, the steps to get to contribution margin before were, you know, SMA and the data team had to aggregate data across 30 spreadsheets.
[617.7s] **Shaan Ahuja**: I wanted to show examples here and we can leave this in the appendix if he wants to just click in and actually see how messy some of these sheets were.
[625.1s] **Shaan Ahuja**: There was these, there were these sheets that we had to manually upkeep, such as our master skew list, our bundling unbundling key, our tax allocation, our tariff allocation table that was, you know, that takes about four hours or so to upkeep Every month.
[643.9s] **Shaan Ahuja**: And then of course aggregating all the transactional data from Flexport and Ship.
[648.3s] **Shaan Ahuja**: Noted.
[648.8s] **Shaan Ahuja**: This is not something that we were solving with phase one.
[652.6s] **Shaan Ahuja**: And then finally there's this effort to join all of these data sources into contribution margin and sma.
[660.5s] **Shaan Ahuja**: When I was visiting the eight sleep office, you showed me that visualization of all the table joins you were doing.
[667.5s] **Shaan Ahuja**: I think that really illustrates the complexity that was required just to get to a simple number here.
[674.5s] **Shaan Ahuja**: So that was the process before dos.
[677.6s] **Shaan Ahuja**: Over the past month we have introduced, and I'm going to add a lot more color to these slides, we've introduced a platform which consolidates all our data from these 30x sheets into one central place.
[690.6s] **Shaan Ahuja**: You'll notice at the bottom right here it says 2,593 different SKUs.
[696.6s] **Shaan Ahuja**: Prior to DOS, our best source of truth had 700 SKUs.
[700.8s] **Shaan Ahuja**: So there was a ton of mismatches across systems and we have spent countless hours on data reconciliation to get everything into one place.
[711.3s] **Shaan Ahuja**: Second is we now can model these bundling relationships which is crucial for contribution margin calculation today.
[721.7s] **Shaan Ahuja**: This must be manually like kind of derived as we get flex port shipment information and there's complex allocation that's done requiring these scripts.
[732.2s] **Shaan Ahuja**: The goal is to have this completely automated away in dos.
[736.0s] **Shaan Ahuja**: And then the two.
[737.2s] **Shaan Ahuja**: The third and fourth key features here is we now do relationship management between what we call our SKUs on the website and what we call our SKUS internally.
[747.5s] **Shaan Ahuja**: This helps.
[748.1s] **Andrew Foong**: Okay, this one is key.
[749.5s] **Andrew Foong**: I'm just going to jump right here.
[750.9s] **Shaan Ahuja**: Okay.
[751.4s] **Andrew Foong**: And I feel like we should lead with this over the amount of time it saves the day.
[754.4s] **Andrew Foong**: Data team.
[754.9s] **Shaan Ahuja**: Yep, sure.
[755.6s] **Andrew Foong**: I feel like that one's going to be less so.
[757.9s] **Andrew Foong**: And the number 40 is a little hard to believe.
[760.5s] **Andrew Foong**: I think it might actually be 40.
[764.3s] **Andrew Foong**: Is this.
[765.3s] **Andrew Foong**: It would actually take you 40 hours a month to do this though.
[769.6s] **Andrew Foong**: No.
[770.1s] **Andrew Foong**: Are you asking me?
[771.6s] **Andrew Foong**: Yeah.
[772.6s] **Shaan Ahuja**: Sorry.
[773.2s] **Sma Chu**: You might have cut out.
[774.7s] **Shaan Ahuja**: Yeah.
[775.3s] **Sma Chu**: So whatever it's worth, like just to be clear, like, it didn't take me, it didn't take me very much time.
[780.9s] **Sma Chu**: It's, it's, it's that I had to hack stuff together that could get inconsistent and then that took away my time from other things for me to just sit there and fuck with the spreadsheet.
[789.7s] **Sma Chu**: I actually do think that it probably was saving.
[794.0s] **Sma Chu**: If you add in everything it takes to calculate CN, that's not necessarily just product catalog related things, it's easily 40.
[802.3s] **Shaan Ahuja**: Yeah.
[802.7s] **Andrew Foong**: Yeah.
[803.1s] **Andrew Foong**: I would not.
[804.2s] **Andrew Foong**: Okay, let's revisit this one.
[805.6s] **Andrew Foong**: But I think if we frame it from how long it takes Jackie and also Nick to maintain catalog mappings, then to me that's probably like eight hours a month.
[818.8s] **Andrew Foong**: And then if we throw in another like 16 hours from the data team or 12 hours from the data team to like clean and reconcile the relationship tables, then we get to about 20 hours per week.
[835.3s] **Andrew Foong**: And I feel like that is very.
[836.9s] **Andrew Foong**: Like, that's very blue.
[837.9s] **Andrew Foong**: If we told Nick 40s and like, what the hell are you doing?
[841.4s] **Andrew Foong**: Yeah, 20 is still good.
[843.0s] **Andrew Foong**: So let's keep that.
[844.2s] **Andrew Foong**: I think let's move this slide to after the one he's going to care about the most is.
[848.5s] **Andrew Foong**: Go back to.
[852.0s] **Shaan Ahuja**: Is this one right here, right?
[854.0s] **Andrew Foong**: Yes.
[854.5s] **Andrew Foong**: Relationship maintenance.
[855.6s] **Andrew Foong**: So I think the key thing to highlight here is.
[860.8s] **Andrew Foong**: So I got small route before.
[864.3s] **Andrew Foong**: Unless you have this linkage between what is a supply side skew and the demand skew, it's going to be very hard for you to know what the landed cost is for each product that is sold.
[879.1s] **Andrew Foong**: What are your actual cogs for that?
[881.3s] **Andrew Foong**: Today you can figure out what the cogs are just by averaging stuff out.
[885.5s] **Andrew Foong**: You can't do it at a unit level.
[886.9s] **Andrew Foong**: So this gives you the ultimate level of granularity, which is eventually going to get you the correct.
[892.1s] **Andrew Foong**: Or it's going to get you.
[893.3s] **Andrew Foong**: Allow you to do whatever inventory value calculation that you want to do.
[900.2s] **Shaan Ahuja**: Yep.
[900.9s] **Andrew Foong**: Yeah.
[901.5s] **Andrew Foong**: So I feel like that one's huge.
[902.8s] **Andrew Foong**: And then external system integrations is also fantastic.
[905.7s] **Shaan Ahuja**: Yeah.
[906.1s] **Shaan Ahuja**: And I think there's ways I can.
[908.0s] **Shaan Ahuja**: Like, this is a rough draft this morning.
[909.9s] **Shaan Ahuja**: I can definitely spruce this up too, to have, you know, system integrations.
[913.6s] **Shaan Ahuja**: You see the SKU and dos and then there's a small screenshot of Stripe, Flexport, Medusa, and it shows the same sku.
[920.8s] **Shaan Ahuja**: And then relationship maintenance too.
[922.6s] **Shaan Ahuja**: Like, you know, there's more illustrative ways to show the value here.
[928.9s] **Andrew Foong**: Yeah.
[932.0s] **Shaan Ahuja**: What about these slides?
[933.7s] **Shaan Ahuja**: We can change the verbiage, but showing the data consolidation, I think is an instant value add that anyone would understand.
[941.2s] **Shaan Ahuja**: And then bundling and unbundling.
[945.5s] **Andrew Foong**: I think this is something that Mateo taught me recently.
[948.7s] **Andrew Foong**: He was like, I don't want to hear obvious shit.
[951.4s] **Andrew Foong**: Data consolidation, the catalog, that's like, that's not the point.
[955.1s] **Andrew Foong**: That's table mistakes.
[956.9s] **Andrew Foong**: Bundling and unbundling.
[958.5s] **Andrew Foong**: That one's huge because, like, bundles today live in somebody's head.
[963.3s] **Andrew Foong**: And so there's just no way to bundle and unbundle.
[965.4s] **Andrew Foong**: You have to ask somebody, like literally ask them what is in this bundle?
[969.8s] **Andrew Foong**: And so that one's huge.
[971.1s] **Andrew Foong**: And so if you Ever want to know what was shipped and what components made it to the three pl?
[975.8s] **Andrew Foong**: You got to go find somebody in China or you got to go talk to Nick Baker and he'll kind of know.
[980.3s] **Andrew Foong**: And so if Nick's ever out, like no one's going to know.
[983.2s] **Andrew Foong**: And then so that I would almost do.
[984.8s] **Andrew Foong**: Bundling automations allows you to get to the mapping and the relationship of demand and supply side.
[990.2s] **Shaan Ahuja**: Yeah.
[990.6s] **Shaan Ahuja**: Okay.
[991.1s] **Shaan Ahuja**: I like that a lot.
[991.8s] **Shaan Ahuja**: Actually.
[992.3s] **Shaan Ahuja**: It should be a continuous like, like journey how one feature and benefit leads to the next rather than just like four fragmented functions.
[1001.0s] **Andrew Foong**: And the way we want to do this is you want to like, you don't want to like scare him, but you want to say like, look, if you do, if you don't do this, you just, you like your data from one system, you can never get it to the, to the next step to the next step.
[1015.6s] **Andrew Foong**: And if your goal is to get like landed costs and inventory value and to get true cogs, you need to be able to link the data across the steps.
[1024.2s] **Andrew Foong**: And the catalog allows us to do that.
[1028.2s] **Shaan Ahuja**: Yeah, I'm there with you.
[1029.6s] **Shaan Ahuja**: That on the messaging of master data was the first step into a journey to really clean financial books.
[1039.3s] **Shaan Ahuja**: Yeah.
[1040.8s] **Shaan Ahuja**: Instead of data consolidation, then there were two other candidates for features I wanted to call out.
[1048.4s] **Shaan Ahuja**: One was going to be role based access control, showing that only certain folks have write access to the catalog, showing data integrity.
[1056.3s] **Shaan Ahuja**: And then the second part is like email notifications.
[1059.3s] **Shaan Ahuja**: Do you think those are valuable or should I just leave?
[1062.7s] **Andrew Foong**: I would put bundling and bundling and then relationship between supply and demand skew there.
[1067.3s] **Shaan Ahuja**: Yeah.
[1067.7s] **Andrew Foong**: Talk about how that gets us to inventory value and costs.
[1070.7s] **Andrew Foong**: And then I'd put external system integration and email notifications next to each other.
[1075.0s] **Andrew Foong**: So now I would say like before somebody had to remember to email people.
[1080.0s] **Andrew Foong**: And like in the past Alicia has told us that people didn't email her when they changed skus on the website or changed bundles.
[1088.3s] **Andrew Foong**: And like that messed up her entire leapfin flow and she had to like scramble to fix that.
[1093.9s] **Andrew Foong**: And so with our automatic system integrations and our automatic notifications, you won't have that happen again.
[1107.2s] **Shaan Ahuja**: Yeah.
[1107.9s] **Andrew Foong**: Okay.
[1108.5s] **Shaan Ahuja**: I like it a lot.
[1111.2s] **Andrew Foong**: Because Alicia reports to Nick.
[1112.9s] **Andrew Foong**: So.
[1113.9s] **Shaan Ahuja**: Okay.
[1114.4s] **Andrew Foong**: He wants to make sure she's saving time.
[1120.7s] **Shaan Ahuja**: All right, that that checks out.
[1125.2s] **Shaan Ahuja**: So like in the hero's journey of this, of this slide deck.
[1128.8s] **Shaan Ahuja**: Right.
[1129.0s] **Shaan Ahuja**: So it's here was our goal here, all the trials and tribulations, the problems we had, here's the solution.
[1136.8s] **Shaan Ahuja**: You know, this is the rebirth and Now I wanted to get to a slide showing the quantitative benefits that DOS has had across the team.
[1146.7s] **Shaan Ahuja**: I know a lot of this is like, we haven't realized it yet, but these are, these are what the anticipated benefits are going to be.
[1157.8s] **Shaan Ahuja**: I was going to represent this as time.
[1159.8s] **Shaan Ahuja**: I think that still, still makes sense.
[1162.8s] **Andrew Foong**: I think I would even say something like this.
[1166.6s] **Andrew Foong**: So this is our estimation on how much time we've saved.
[1169.6s] **Shaan Ahuja**: Right.
[1170.0s] **Andrew Foong**: So it took 20 hours before, which is what we're going to go with.
[1173.0s] **Andrew Foong**: I think you'd say now it takes like, I don't know, one to two hours, if that, or maybe one.
[1180.2s] **Andrew Foong**: It's just like people are updating constantly.
[1182.0s] **Andrew Foong**: Right, sure.
[1182.9s] **Andrew Foong**: So I would reframe that.
[1185.2s] **Andrew Foong**: And then the other part is the hidden cost or the hidden value, which is not related to time.
[1192.7s] **Andrew Foong**: It's related to, like, what background things do I need to keep in my head.
[1198.4s] **Andrew Foong**: It's related to like mental load.
[1202.5s] **Shaan Ahuja**: Yep.
[1203.4s] **Andrew Foong**: Cognitive load.
[1204.5s] **Andrew Foong**: Right.
[1205.3s] **Andrew Foong**: So it reduces the time and effort needed to maintain the catalog, which directly contributes to an easier time putting together contribution margin reporting and closing the books faster at the end of the month because this data is then available.
[1226.1s] **Andrew Foong**: And then two, like a significant reduction in cognitive load for managing the catalog because it's automatically letting people know who.
[1234.6s] **Andrew Foong**: When things get updated.
[1237.0s] **Shaan Ahuja**: Yeah.
[1240.4s] **Shaan Ahuja**: I want to tie it back to like we now have.
[1243.3s] **Shaan Ahuja**: The team will have more cognitive load to focus on additive efforts for scaling the business.
[1250.9s] **Shaan Ahuja**: Right.
[1251.2s] **Shaan Ahuja**: Instead of just, you know, putting out fires and maintaining a system that is spewing out bad, you know, oil and data across the team.
[1260.3s] **Shaan Ahuja**: Now they're unlocked.
[1263.8s] **Shaan Ahuja**: But I don't want to come off as too salesy.
[1267.7s] **Sma Chu**: And this is just.
[1268.5s] **Sma Chu**: This is fundamentally still about cm, right?
[1273.4s] **Shaan Ahuja**: It is about cm, yes.
[1276.6s] **Sma Chu**: Because I see very much a distinction between like, the core things that the product catalog enables just in and of itself versus cm.
[1283.5s] **Sma Chu**: And I think for the CM side, time savings, yes, is like the most obvious pain.
[1288.2s] **Sma Chu**: But it's also.
[1289.0s] **Sma Chu**: And I don't want reading it in here.
[1290.3s] **Sma Chu**: And that's why I do think it's.
[1291.1s] **Andrew Foong**: Helpful to call off.
[1291.9s] **Sma Chu**: We're able to get to this level of granularity that we were not able to before.
[1295.1s] **Sma Chu**: So we literally can learn something that we were able to.
[1298.1s] **Andrew Foong**: Exactly.
[1298.8s] **Andrew Foong**: And I think, like, I would almost not frame it around cm because while it does, like, CM is one of the outputs, I think if we only focus on cm, it kind of undersells what this platform is going to do.
[1309.2s] **Shaan Ahuja**: Okay, yeah, I totally agree.
[1312.9s] **Shaan Ahuja**: I agree with that.
[1313.8s] **Shaan Ahuja**: Because, like.
[1317.1s] **Andrew Foong**: Yeah, the primary Goal is to.
[1320.0s] **Shaan Ahuja**: It's a demand one.
[1322.7s] **Shaan Ahuja**: Right.
[1323.5s] **Andrew Foong**: Streamline, we think.
[1330.8s] **Andrew Foong**: All right.
[1331.5s] **Andrew Foong**: Is this revenue ops small?
[1334.6s] **Andrew Foong**: Kind of.
[1336.5s] **Sma Chu**: I don't think of it as rev ops in, like, the way B2B SAS thinks about it, it's like there's a supply chain term for it.
[1346.9s] **Andrew Foong**: I feel like.
[1347.7s] **Andrew Foong**: No.
[1348.1s] **Andrew Foong**: Okay.
[1348.6s] **Andrew Foong**: It's streamlined supply chain management and financial reporting.
[1357.9s] **Sma Chu**: Because that management piece has an enormous amount of overhead in different ways.
[1361.3s] **Sma Chu**: And then what happens is, like, once you get into the sprawl of spreadsheet land, it's really hard to come out of it if you don't have something like dos.
[1370.3s] **Andrew Foong**: Yeah.
[1371.1s] **Shaan Ahuja**: Yeah.
[1373.2s] **Andrew Foong**: Yep.
[1373.7s] **Andrew Foong**: And then like, this also leaves you open to eventually.
[1375.8s] **Andrew Foong**: If you want to replace netsuite as our ledger, you can do that too.
[1379.6s] **Shaan Ahuja**: Yeah, that's a good call out too.
[1381.5s] **Shaan Ahuja**: He's going to probably mention.
[1383.1s] **Shaan Ahuja**: Probably going to mention NetSuite and L. Net suite factors in here.
[1388.3s] **Andrew Foong**: Don't do it unless he asks.
[1389.9s] **Shaan Ahuja**: Yeah.
[1390.8s] **Shaan Ahuja**: What I do here.
[1392.3s] **Andrew Foong**: Yeah.
[1392.5s] **Andrew Foong**: I think supply chain management is the biggest one.
[1394.3s] **Andrew Foong**: And like, in order to kick off supply chain management, you need the catalog to know, like, what are the supplies in your chain?
[1401.2s] **Andrew Foong**: I guess.
[1403.2s] **Andrew Foong**: Yes, you can quote me on that one.
[1406.0s] **Shaan Ahuja**: And then I can.
[1407.0s] **Shaan Ahuja**: Yeah, we're gonna.
[1407.8s] **Shaan Ahuja**: We're gonna steal that one for the prerequisites.
[1412.2s] **Shaan Ahuja**: Then I'm gonna make these much larger in terms of scope, where it's like.
[1418.8s] **Shaan Ahuja**: Like clean master data.
[1422.4s] **Shaan Ahuja**: And then it's streamline or a different word for contribution margin reporting.
[1428.8s] **Shaan Ahuja**: And then finally, like, unlock demand planning and production planning capabilities.
[1434.3s] **Andrew Foong**: Yeah.
[1434.6s] **Andrew Foong**: Maybe it's like the prerequisites for good supply chain.
[1438.4s] **Andrew Foong**: And like, how does that impact financial reporting?
[1441.7s] **Andrew Foong**: Right.
[1442.0s] **Andrew Foong**: Because a clean supply chain.
[1443.6s] **Andrew Foong**: Clean supply chain data, the master catalog that directly impacts our ability to generate granular, clean, accurate, complete financial reports.
[1454.5s] **Andrew Foong**: So you tie those two together, I think.
[1456.8s] **Shaan Ahuja**: Yeah.
[1457.3s] **Shaan Ahuja**: Okay.
[1457.8s] **Shaan Ahuja**: I could almost make a graphic here where.
[1460.0s] **Shaan Ahuja**: Or like, split these up into two different text groups where it's like, these are the supply chain management goals.
[1467.8s] **Shaan Ahuja**: And then it's like master data.
[1469.8s] **Shaan Ahuja**: Yeah, Operations this and that.
[1472.8s] **Shaan Ahuja**: And then we have our financial goals on the right here.
[1475.4s] **Shaan Ahuja**: And it'll be a mapping of, you know, you both need master data cleanliness and transactional data cleanliness to get to contribution margin.
[1484.3s] **Andrew Foong**: Yeah.
[1485.2s] **Shaan Ahuja**: Yeah.
[1487.8s] **Andrew Foong**: Great, Great.
[1489.0s] **Andrew Foong**: Okay.
[1489.9s] **Andrew Foong**: And then I think the last slide.
[1492.6s] **Andrew Foong**: What we want to do.
[1493.7s] **Andrew Foong**: I just talked to Luke about this.
[1495.8s] **Shaan Ahuja**: Yeah.
[1496.5s] **Andrew Foong**: But we want to say how the catalog.
[1500.6s] **Andrew Foong**: Master data gives us the.
[1505.8s] **Andrew Foong**: The foundation to now work on inbound.
[1509.4s] **Andrew Foong**: And so inbound is.
[1514.1s] **Andrew Foong**: What is this?
[1517.0s] **Andrew Foong**: Inbound is procurement.
[1519.5s] **Andrew Foong**: Invoice freight shipments, receipts.
[1525.4s] **Andrew Foong**: And then it also gets you the ability to take that inbound and map it to the outbound, which is going to be customer shipments and order costs.
[1535.7s] **Andrew Foong**: And then that gets you inventory and cogs at the unit level.
[1541.0s] **Andrew Foong**: Yeah, that gets you to demand planning and say, like, you know, the next thing that we want to work together on is inbound.
[1552.0s] **Shaan Ahuja**: Should I just pitch it as the whole thing and, like, start it with.
[1555.8s] **Shaan Ahuja**: Inbound is the beginning, but it's.
[1558.2s] **Shaan Ahuja**: It is that four.
[1559.5s] **Andrew Foong**: I would pitch it as.
[1561.0s] **Andrew Foong**: This is our end to end vision with dos that we work with Andrew on.
[1565.6s] **Andrew Foong**: And we can tackle these next steps together or in order.
[1569.9s] **Andrew Foong**: But tackling them in order probably makes the most sense.
[1574.8s] **Andrew Foong**: Yeah, yeah, something like that.
[1576.6s] **Shaan Ahuja**: I don't know.
[1577.0s] **Andrew Foong**: You can work that out with Luke if he's able to join the call.
[1580.2s] **Shaan Ahuja**: Okay, cool.
[1583.2s] **Shaan Ahuja**: Planning.
[1588.0s] **Shaan Ahuja**: UMD unlocks us for unbounded.
[1596.6s] **Shaan Ahuja**: That's all right.
[1598.9s] **Shaan Ahuja**: I'm going to clean this up a bunch and then I'll send you a draft tonight if that works.
[1603.9s] **Andrew Foong**: Yeah, yeah.
[1605.6s] **Shaan Ahuja**: And then we can, like, wordsmith it together over tomorrow.
[1609.4s] **Andrew Foong**: Perfect.
[1610.4s] **Shaan Ahuja**: Yeah.
[1611.2s] **Shaan Ahuja**: Cool.
[1611.6s] **Andrew Foong**: Thanks so much for helping put this together.
[1613.3s] **Shaan Ahuja**: Of course.
[1613.9s] **Andrew Foong**: Of course.
[1615.4s] **Shaan Ahuja**: Yeah.
[1615.8s] **Shaan Ahuja**: This is like, this is a huge win for our team, too, to be part of these conversations as well, so appreciate the inclusion here.
[1623.4s] **Shaan Ahuja**: Cool.
[1623.8s] **Andrew Foong**: But we can't start it until the catalog is launched, so no looking.
[1629.1s] **Shaan Ahuja**: We're looking good.
[1631.3s] **Shaan Ahuja**: I'm excited to switch everything over to prod for the integrations.
[1635.4s] **Shaan Ahuja**: I did discover some boms that were missing yesterday, so go and clean all that up tonight.
[1643.2s] **Shaan Ahuja**: But in terms of, like, usage from the China team, Alex and I were actually discussing yesterday, something that's kind of still keeping us up at night is we want to make sure that they feel the value here and that there is enough drivers to get them to actually adopt the solution.
[1660.5s] **Shaan Ahuja**: Until that happens, it's almost like we need to be on top of any SKU change that happens across the business.
[1666.6s] **Shaan Ahuja**: And we need these advocates, these spies who will let us know if they see anything.
[1672.3s] **Shaan Ahuja**: And now actually that we get Flexport data, we can find that out very quickly.
[1678.2s] **Shaan Ahuja**: As soon as a different SKU is mentioned in Flexport that we don't know, we will be notified of that.
[1684.1s] **Shaan Ahuja**: But, you know, how do we.
[1688.6s] **Shaan Ahuja**: How do we continue to drive adoption with Jackie's team?
[1691.6s] **Andrew Foong**: Yeah, I think it's going to be a little bit of like, you know, they're going to be charging ahead.
[1699.4s] **Andrew Foong**: They use it, you know, or something leaks through, like you patch that leak and very forcefully Push it back into this flow.
[1708.1s] **Shaan Ahuja**: Yeah.
[1709.0s] **Andrew Foong**: And like, you know, the more that they use this flow, I think hopefully they'll be like, look, here's what's not working for me.
[1714.6s] **Andrew Foong**: Here's what is working for me.
[1716.0s] **Shaan Ahuja**: Yeah.
[1716.9s] **Andrew Foong**: But I think, like, at this point, if they've told us that there are no problems and they're also just like, not making skews yet for whatever reason because they don't have anything new to make yet, I think we kind of gotta wait.
[1734.0s] **Andrew Foong**: And the more things we pile onto the system, the more that they'll be forced to kind of get.
[1738.8s] **Andrew Foong**: Go through this route.
[1740.0s] **Shaan Ahuja**: Yeah.
[1740.4s] **Andrew Foong**: So that's why phase two is very important as well.
[1743.5s] **Shaan Ahuja**: Agreed.
[1744.4s] **Shaan Ahuja**: And that's also why I wanted to push really hard on getting everything set up on the website so that, you know, Nick and Nick, Bob and Ryan can help advocate, you know, from other.
[1754.8s] **Andrew Foong**: Parts of the business.
[1756.0s] **Andrew Foong**: One thing that I do want to talk about is I feel like over the past couple weeks there's been.
[1761.4s] **Andrew Foong**: We found some more missing data.
[1762.5s] **Andrew Foong**: We found some more missing data.
[1763.4s] **Andrew Foong**: We found some more missing data.
[1765.2s] **Andrew Foong**: What can we do to do a full sweep of that?
[1768.5s] **Andrew Foong**: Is there a way to say here's all of the records where data is missing?
[1775.9s] **Andrew Foong**: Yes.
[1777.2s] **Sma Chu**: Yeah.
[1778.2s] **Sma Chu**: Part of why it's taken me a bit also is just because I'm trying to compile a list of everything that's missing.
[1784.6s] **Sma Chu**: I probably shouldn't have done this in batch, but it's also because I'm trying to think about structurally on our end, what the data model is supposed to look like.
[1793.2s] **Sma Chu**: I can help with this part for sure.
[1794.9s] **Andrew Foong**: Okay.
[1795.2s] **Sma Chu**: Because fundamentally I, you know, what I'm trying to get to, obviously, is like, can I repeat what I did in September or do it better?
[1804.7s] **Sma Chu**: And like, there's definitely some things that are missing here that I used to just hack together that I think might be easier.
[1812.8s] **Sma Chu**: And this, this is where I can.
[1814.0s] **Sma Chu**: I can get on a.
[1816.0s] **Sma Chu**: We can do a session later too, so we can talk through some of these things.
[1819.2s] **Andrew Foong**: Yeah, I think it'd be amazing if you guys just are able to hop on live for periods of time to.
[1825.1s] **Andrew Foong**: To just power through that and sma.
[1827.7s] **Andrew Foong**: Maybe like you're even sending stuff over to the team, like in piecemeal, while you're also continuing to like, hack on stuff just to.
[1835.8s] **Andrew Foong**: To really nail this one out.
[1838.2s] **Shaan Ahuja**: Yeah.
[1839.0s] **Shaan Ahuja**: And I think being flagged like as.
[1841.0s] **Shaan Ahuja**: As you catch anything small, like I'm going to do another.
[1844.7s] **Shaan Ahuja**: Just walkthrough while I do the BOM upload today to make sure that you know, there isn't anything glaring that I'm missing here, but maybe it'd just be best if we set up some like time for tomorrow or even tonight to just have a little bit of a working session.
[1861.9s] **Sma Chu**: Yeah, that's what I'm thinking as well, because I'm trying to get this done asap.
[1866.5s] **Sma Chu**: I think the main thing is like.
[1869.0s] **Andrew Foong**: There'S.
[1874.7s] **Sma Chu**: The main thing I'm seeing is like, like there's stuff filled in sometimes and then stuff that's not filled in in terms of like linkages.
[1880.3s] **Andrew Foong**: And I think this is the main.
[1881.3s] **Sma Chu**: Like what I, what I want to just make sure, like I'm understanding how the schema is supposed to actually work here for you, but I think on my end I'm starting to figure out what the sort of core concepts are and how I'm going to bring in the data from these other pieces.
[1894.5s] **Sma Chu**: And then in theory over time we swapped them for, for dos tables.
[1898.3s] **Shaan Ahuja**: But yeah, okay.
[1903.6s] **Shaan Ahuja**: And I was doing, I was doing a, like a run through of the system last night just to make sure that we were in a good spot data cleanliness wise.
[1910.8s] **Shaan Ahuja**: And then there's.
[1911.5s] **Shaan Ahuja**: Yeah, there's like three issues.
[1912.7s] **Shaan Ahuja**: I noticed that.
[1914.5s] **Shaan Ahuja**: I think you also noticed MA here is like one, we still have some typos in the system, so we need to clean those up.
[1921.1s] **Shaan Ahuja**: Two, we have some regional variants and SKUs that I think are missing the regional variant linkages.
[1927.7s] **Shaan Ahuja**: And then third is, Andrew, you and I discovered it's very easy to misallocate the region variant to the parent generation.
[1938.3s] **Shaan Ahuja**: Sadly, nothing on our end, but it was just the data quality of the catalog before.
[1945.0s] **Shaan Ahuja**: So we need to make sure those are all taken care of.
[1950.2s] **Sma Chu**: And then can you open the demand side real quick?
[1952.8s] **Shaan Ahuja**: Yeah, yeah.
[1953.8s] **Andrew Foong**: Also, sorry guys, I got a drop.
[1955.5s] **Shaan Ahuja**: Okay, no worries, Andrew.
[1956.7s] **Shaan Ahuja**: We'll.
[1956.9s] **Shaan Ahuja**: We'll catch up later.
[1958.0s] **Sma Chu**: I actually need to run too, but I can, I can spend some more time, I think either later tonight or like we can find some time for sure tomorrow.
[1963.7s] **Shaan Ahuja**: Yeah, let's do that.
[1964.8s] **Shaan Ahuja**: We have to hop in a meeting too.
[1966.5s] **Sma Chu**: Okay, cool.
[1967.2s] **Sma Chu**: Yeah, I was just gonna say I just.
[1969.0s] **Sma Chu**: Should all these be filled in?
[1970.3s] **Sma Chu**: Because if not, then I feel like I need to fill them in in terms of the linkages.
[1973.9s] **Andrew Foong**: With the supply.
[1975.2s] **Shaan Ahuja**: All these linkages we got from.
[1979.3s] **Sma Chu**: We.
[1979.4s] **Shaan Ahuja**: Might need to figure out some way.
[1980.1s] **Sma Chu**: To backfill on our side.
[1981.6s] **Shaan Ahuja**: I agree.
[1982.6s] **Andrew Foong**: Yeah.
[1983.0s] **Shaan Ahuja**: And I have a good way of.
[1983.8s] **Sma Chu**: Doing I can help with.
[1985.4s] **Andrew Foong**: Okay.
[1985.7s] **Sma Chu**: Okay, perfect.
[1986.4s] **Sma Chu**: Sorry, I don't want to keep you either.
[1989.4s] **Sma Chu**: Okay.
[1989.9s] **Sma Chu**: All right, good.
[1990.8s] **Shaan Ahuja**: We'll talk later.
[1992.1s] **Shaan Ahuja**: Bye.
