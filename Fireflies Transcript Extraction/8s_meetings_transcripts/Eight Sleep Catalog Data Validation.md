# Eight Sleep Catalog Data Validation

_Date: 2025-10-28T16:30:00.000Z_

## Speakers
- Shaan Ahuja (id: 0)
- Andrew Foong (id: 1)
- Alex Rakestraw (id: 2)
- Sma Chu (id: 3)

## Transcript

[16.1s] **Shaan Ahuja**: Yo, yo.
[52.7s] **Andrew Foong**: Hey, guys.
[53.8s] **Andrew Foong**: How's it going?
[55.0s] **Shaan Ahuja**: Good.
[57.0s] **Shaan Ahuja**: Cool.
[60.0s] **Andrew Foong**: How's the fire from yesterday?
[63.4s] **Alex Rakestraw**: Dude?
[63.9s] **Alex Rakestraw**: It's highly flammable.
[66.7s] **Alex Rakestraw**: Oh, no.
[68.2s] **Alex Rakestraw**: We have, as part of our original go to market motion, made a lot of promises about integrations with companies that are not stripe and not ship, and in some cases, are using, like, XML to transmit data to, like, three PLs in different countries.
[85.5s] **Alex Rakestraw**: And long story short, we figured out there was, like, a pretty wide gulf between the XMLs we were sending and the XMLs the warehouse was receiving.
[95.0s] **Andrew Foong**: Fantastic.
[96.4s] **Andrew Foong**: Yeah, dude.
[98.1s] **Alex Rakestraw**: I mean, it was, like, a little bit of debugging on US hours, and then a lot of debugging overnight with that warehouse, and we're just, like, flying, like, you know.
[107.2s] **Andrew Foong**: Yeah.
[108.4s] **Andrew Foong**: Is it all better?
[110.0s] **Alex Rakestraw**: It's in progress.
[111.2s] **Alex Rakestraw**: I mean, a lot of the, like, discussion that's happening right now is not, like, you know, is this a technology issue?
[117.5s] **Alex Rakestraw**: It's like, can we underwrite some of these, like, ancient systems that people want integrations built with?
[124.5s] **Alex Rakestraw**: Like, you know, anyone can build these integrations, but there's a reason why people haven't really gone to market with them, and it's probably, like, unreliable.
[134.2s] **Andrew Foong**: Yep.
[135.4s] **Andrew Foong**: Got.
[136.6s] **Alex Rakestraw**: Yeah, Sean.
[137.3s] **Alex Rakestraw**: Sean was on that last night.
[139.3s] **Alex Rakestraw**: I don't know if I mentioned this, but I've been working pretty hard on Verve Coffee, you know, one of our other big clients.
[147.5s] **Shaan Ahuja**: There he is.
[148.1s] **Shaan Ahuja**: There he is.
[149.0s] **Shaan Ahuja**: Hello, hello, hello.
[152.5s] **Shaan Ahuja**: All right, cool.
[154.1s] **Andrew Foong**: Allison is catching me up on the fire.
[157.0s] **Andrew Foong**: So it sounds like you guys have a lot of stuff going on.
[161.3s] **Andrew Foong**: My goal today is to set expectations on, like, how we're looking on the eight sleep side.
[170.3s] **Andrew Foong**: Like, one of the things that I've kind of noticed is seems like not every time I open the catalog, but many times I open the catalog in DOS to, like, look at the sku.
[182.8s] **Andrew Foong**: There's like, either something missing on the BOM side, the component side, or, like, a mapping or something like that.
[190.1s] **Andrew Foong**: So I want to, one, know what your bandwidth looks like, because I want to be respectful of you guys.
[197.3s] **Andrew Foong**: Have a major fire going on.
[199.5s] **Andrew Foong**: Two, we need to finish our ship by November 1st, because we.
[206.7s] **Andrew Foong**: Like, that is our deadline to get this done and signed off, so we don't have to wait till December 1st to do this.
[212.1s] **Andrew Foong**: So we have a very tight window.
[214.0s] **Shaan Ahuja**: Yeah.
[214.8s] **Andrew Foong**: And I want to switch over stuff on ship and stripe this week so we can call it a day and move on to phase two, which we need to finish by January.
[226.9s] **Andrew Foong**: So, that being said, how are you guys feeling on your bandwidth to work on this stuff?
[234.5s] **Andrew Foong**: Maybe we start there and Then two is like, what are we doing to close up the data gaps?
[239.2s] **Shaan Ahuja**: Yeah.
[239.6s] **Andrew Foong**: And where can I help?
[241.3s] **Andrew Foong**: Sure.
[242.5s] **Shaan Ahuja**: I pulled in different firefighters to fight our fire.
[246.2s] **Shaan Ahuja**: So I am dedicated fully to eight sleep.
[249.9s] **Shaan Ahuja**: It's our number one priority.
[252.5s] **Shaan Ahuja**: So don't worry about any bandwidth issues from our side.
[256.3s] **Shaan Ahuja**: We want to sprint to the finish line just as you guys do.
[260.3s] **Shaan Ahuja**: In terms of the catalog gaps, there's three data discrepancies that I see.
[266.7s] **Shaan Ahuja**: If there's more, let me know and we can add to this list.
[271.5s] **Shaan Ahuja**: But the three ones, and I think sma we've talked through all of these, is one, there's demand skew and regional SKU mapping issues.
[280.5s] **Shaan Ahuja**: The root cause is a lack of clarity on one, how the actual mapping relationships, and two, the SKU mappings file are missing these mappings.
[290.6s] **Shaan Ahuja**: So I sent a question to Bob and Nick and we should get an answer very soon.
[295.6s] **Shaan Ahuja**: Once we understand we can, we can resolve.
[298.9s] **Shaan Ahuja**: So it's just an information gap.
[301.2s] **Shaan Ahuja**: The second issue is that there's specific ultra components, that.
[304.2s] **Shaan Ahuja**: Ultra bundle components or.
[306.2s] **Shaan Ahuja**: Yeah, ultra bundles, which are missing component data.
[308.9s] **Shaan Ahuja**: There are three, like real SKUs that I have politely asked Jackie for more information on a couple times last week and now just followed up this morning.
[321.9s] **Shaan Ahuja**: Okay.
[322.4s] **Andrew Foong**: If he hasn't responded on that one, and okay, from now on, if you don't hear something in, I don't know, let's call it 24 hours from Jackie, let me know and I will loop in more people.
[337.1s] **Shaan Ahuja**: Okay.
[338.4s] **Sma Chu**: Yeah.
[338.8s] **Andrew Foong**: And also, if I was on that thread and I missed it, that's my bad.
[342.9s] **Andrew Foong**: But help me look out for these, if you would, please, from now on.
[346.0s] **Andrew Foong**: Okay.
[346.3s] **Andrew Foong**: Yeah, because I want to help us move quick.
[350.0s] **Shaan Ahuja**: Yeah.
[353.7s] **Andrew Foong**: Okay, so can you loop me into that thread?
[355.8s] **Andrew Foong**: Ulcer, like ping me so I see the notification?
[359.1s] **Shaan Ahuja**: Yeah.
[360.3s] **Andrew Foong**: Great.
[365.1s] **Andrew Foong**: Okay, cool.
[366.7s] **Shaan Ahuja**: So we'll get an answer for that one one.
[369.3s] **Shaan Ahuja**: But I'll send it to you right after we get to this list.
[371.9s] **Shaan Ahuja**: Okay.
[372.3s] **Andrew Foong**: Thank you so much.
[373.2s] **Shaan Ahuja**: Of course.
[374.1s] **Shaan Ahuja**: So there's three that are real, and then there were a couple that SMA we were looking at, which actually can't find in the MBOM mapping.
[383.1s] **Shaan Ahuja**: So I'm curious if these are typos or if these are truly real.
[387.9s] **Shaan Ahuja**: So the resolution here is, you know, we can do an audit together and find out just looking at the mbom, if these are supposed to exist.
[398.4s] **Shaan Ahuja**: I don't have complete trust that the MBOM file is the ultimate source of truth if it is missing these SKUs as well.
[406.3s] **Shaan Ahuja**: So we just need to get to the bottom of this and get the information.
[410.6s] **Andrew Foong**: Yeah.
[415.3s] **Sma Chu**: If they're not real, we just throw them into the alias table for now, right?
[418.7s] **Shaan Ahuja**: Correct.
[419.2s] **Sma Chu**: Yeah, yeah, I'm fine with that.
[421.2s] **Sma Chu**: I like.
[424.1s] **Sma Chu**: I think it's a win to have the alias table as a concept that enables me to not have to create my own ad hoc stuff that nobody else would have access to unless they had this Google sheet coming out of this.
[439.4s] **Sma Chu**: There's a bunch of different types of validation things that we should go through once we get this first order reporting.
[446.8s] **Andrew Foong**: Done.
[449.1s] **Sma Chu**: That I think can also help flag these types of things so that neither of us, for example, has to go and try to track down whether.
[455.1s] **Andrew Foong**: Or not this stuff is real.
[456.7s] **Shaan Ahuja**: Yeah, yep.
[458.2s] **Shaan Ahuja**: I agree.
[458.9s] **Shaan Ahuja**: There's certain flags, like if a SKU has the name bundle and there are no bundle components.
[464.6s] **Shaan Ahuja**: That's obvious.
[465.2s] **Andrew Foong**: Exactly.
[466.1s] **Sma Chu**: Yes.
[467.0s] **Shaan Ahuja**: If a regional SKU has no engineering versions, that's an issue.
[471.5s] **Shaan Ahuja**: Same, same.
[472.6s] **Shaan Ahuja**: Vice versa.
[473.2s] **Shaan Ahuja**: So completely there with you on the validation side.
[477.8s] **Shaan Ahuja**: Yeah.
[478.0s] **Shaan Ahuja**: We can go through this.
[480.1s] **Shaan Ahuja**: The last one that I have on my list and I haven't seen any more is that there's certain pod 4a17 bundles which are missing their components.
[488.5s] **Shaan Ahuja**: I have the backfill like ready to load in.
[492.7s] **Shaan Ahuja**: I just need to.
[494.5s] **Shaan Ahuja**: I've now gotten out of the fire, so I now can, you know, do the high leverage work here and get that backfilled.
[501.5s] **Shaan Ahuja**: But it's only a handful of SKUs and because it's Pod 4, you may not even.
[507.7s] **Shaan Ahuja**: It's like the very early engineering versions for some Pod 4 components.
[512.9s] **Shaan Ahuja**: So it's possible you may not have even found this issue yet.
[518.9s] **Andrew Foong**: Got it.
[519.8s] **Andrew Foong**: Can we proactively do a sweep?
[521.6s] **Andrew Foong**: I know, I feel like we've done a sweep maybe a couple times, but we seem like we keep finding stuff.
[526.7s] **Andrew Foong**: Is there a way to do like the one final sweep that catches everything?
[531.3s] **Andrew Foong**: So we have a list of things to work down and we can either mark it as like, cool, like we need to fix this asap, or this is like a we can fix this in November kind of thing.
[542.4s] **Andrew Foong**: Right.
[542.6s] **Andrew Foong**: We can, we can separate it.
[545.2s] **Shaan Ahuja**: Yeah.
[546.0s] **Shaan Ahuja**: So let's actually articulate the steps to this final sweep.
[549.4s] **Shaan Ahuja**: If we were to do like this magical script that would check all the.
[554.3s] **Shaan Ahuja**: The data completeness, what would it actually have to do across the whole instance?
[559.6s] **Shaan Ahuja**: From my perspective, every, every generation must link to the specific product line.
[570.4s] **Shaan Ahuja**: All region variants link to the correct generation.
[580.3s] **Shaan Ahuja**: All SKUs link to the correct region variant.
[586.0s] **Shaan Ahuja**: All skews with type equal bundle have components greater than zero.
[598.0s] **Shaan Ahuja**: All demand skews have an associated regional variant.
[607.3s] **Shaan Ahuja**: This is tbd based off of the discussion with Bob.
[613.4s] **Shaan Ahuja**: Is there any other check?
[615.5s] **Andrew Foong**: What about demand skis?
[616.9s] **Andrew Foong**: Demand skis?
[617.5s] **Andrew Foong**: Overseas regional.
[618.4s] **Andrew Foong**: Never mind.
[621.4s] **Sma Chu**: Can we also make sure that everything has.
[624.7s] **Sma Chu**: Everything should have volume, everything should have tariff percentages in terms of product lines at least.
[630.1s] **Sma Chu**: I've been just handling these myself for now, but it'd be helpful to just make sure that we have checks for those.
[637.5s] **Andrew Foong**: All right.
[637.9s] **Shaan Ahuja**: Small.
[638.1s] **Andrew Foong**: If you come across more stuff like that, drop it in the DOS channel and let's.
[643.5s] **Sma Chu**: Well, let's not.
[644.3s] **Sma Chu**: The tariff stuff is literally on.
[645.8s] **Sma Chu**: On me to just solve.
[647.1s] **Sma Chu**: I just want to.
[648.3s] **Sma Chu**: Is the final sweep that we go through it.
[650.5s] **Shaan Ahuja**: Okay.
[651.2s] **Sma Chu**: You see what I'm saying?
[652.5s] **Sma Chu**: Like, it's not something I think.
[653.5s] **Sma Chu**: Sean, it's not part of the DOS catalog.
[657.4s] **Shaan Ahuja**: It's.
[658.6s] **Sma Chu**: It's something that the DOS catalog should facilitate.
[660.2s] **Sma Chu**: But, like, the person who's going to go track that down would be me.
[663.0s] **Andrew Foong**: Okay, well, if the DOS catalog is facilitated and you're tracking it down, we should still have it.
[668.3s] **Sma Chu**: Yeah, that's what I'm saying.
[669.0s] **Sma Chu**: I wanted to write it into here, but.
[670.5s] **Andrew Foong**: Okay.
[672.4s] **Andrew Foong**: All right.
[672.7s] **Andrew Foong**: From now on, new stuff you add in the channel as well, just to keep people aware.
[677.5s] **Andrew Foong**: We're all hands on deck for this.
[680.0s] **Andrew Foong**: Okay.
[681.0s] **Andrew Foong**: And then what about all regions exist for every regional variant?
[685.4s] **Shaan Ahuja**: All regions exist for every regional variant.
[690.7s] **Shaan Ahuja**: Yeah, that's more of a.
[694.4s] **Shaan Ahuja**: So, yes.
[696.0s] **Andrew Foong**: Or is that too broad?
[697.3s] **Andrew Foong**: Because there are some regions that just don't have a SKU for some of these things.
[701.0s] **Shaan Ahuja**: Yeah, yeah.
[702.3s] **Shaan Ahuja**: Many of the generations actually have only us or are missing.
[707.6s] **Shaan Ahuja**: But what you're talking about is just data completeness as a whole.
[711.1s] **Andrew Foong**: Yes.
[711.4s] **Shaan Ahuja**: So let's go through.
[712.6s] **Shaan Ahuja**: Let's actually, you know, that should be the first checks.
[718.8s] **Shaan Ahuja**: Data completeness, all generations.
[726.2s] **Shaan Ahuja**: So this is referencing the frozen UPC list.
[745.5s] **Shaan Ahuja**: And then this skews is the fun one.
[750.1s] **Shaan Ahuja**: Skews.
[751.6s] **Shaan Ahuja**: Supply side skews means looking through all the different label control lists, which is about 15 files.
[761.1s] **Shaan Ahuja**: But if it passes, then we have complete certainty.
[764.7s] **Shaan Ahuja**: We're at full completeness, at least from ground truth.
[769.3s] **Shaan Ahuja**: Cool.
[769.7s] **Andrew Foong**: And then I would even do a spot check where you just pop open the catalog, start clicking random skus and seeing if there's anything like blank on the page that doesn't make sense.
[784.0s] **Andrew Foong**: So, like, one of the things for me recently has been looking at the, like, I probably ask you, like the thing that I mentioned in the DOS channel yesterday where I popped up a skew and like, oh, this thing doesn't look like it has demand SKUs and then some things I'll open up and there's like no BOM components and so I think just like clicking around is how I noticed some of these things and it kind of gave me some cost for alarm yesterday.
[816.1s] **Shaan Ahuja**: Got it.
[818.8s] **Shaan Ahuja**: Yep.
[819.3s] **Shaan Ahuja**: So we'll do the same thing on our side as well.
[824.2s] **Andrew Foong**: Yeah.
[824.6s] **Andrew Foong**: And I can click around some more today too and see if I find more things and we just see if it's on the list.
[830.1s] **Shaan Ahuja**: Okay, got it.
[832.7s] **Shaan Ahuja**: So the thing that's going to answer or that's going to fix a lot of these instances where you're seeing blank information is going to be this check, then this check.
[850.4s] **Shaan Ahuja**: I am very confident today about the completeness of generations of region variance and I would say we are at 98% fidelity of SKUs.
[860.3s] **Shaan Ahuja**: Barring this upload I have to do.
[862.7s] **Shaan Ahuja**: I'm also very confident about D and E and don't expect to find many discrepancies.
[869.7s] **Shaan Ahuja**: F I have seen some discrepancies.
[872.1s] **Shaan Ahuja**: So that will be a closer look.
[874.5s] **Shaan Ahuja**: These are the two that's going to answer all the SPA check issues.
[880.7s] **Shaan Ahuja**: Cool.
[881.7s] **Shaan Ahuja**: Yep.
[882.3s] **Andrew Foong**: Great.
[884.9s] **Andrew Foong**: Sounds like we are at the second light at the end of the tunnel, which means we are maybe one more light at the end of the tunnel away from completion based on how I've seen these projects go in my career.
[897.0s] **Andrew Foong**: So don't take the foot off the gas.
[899.9s] **Andrew Foong**: Let's push hard for this.
[903.4s] **Shaan Ahuja**: Yep.
[904.7s] **Shaan Ahuja**: What I'll do today is, you know, I'll paste all of this, put in our slack and then as we go through, actually I'll just put in the canvas and then we'll check everyone off as we complete them.
[918.7s] **Andrew Foong**: Sick.
[920.3s] **Andrew Foong**: And then how would you feel about.
[923.5s] **Andrew Foong**: Well, not how do you feel?
[924.8s] **Andrew Foong**: Let's do a daily stand up for this just to close things out so we can be super tactical and.
[930.8s] **Andrew Foong**: And like if anything is up or moving slow, huddle me anytime during the day and then I'll cuddle you back as soon as I'm out of a meeting and we just like hash this stuff out live and then SMA you.
[943.9s] **Andrew Foong**: All hands on deck for this one through the end of the month so we can launch it.
[948.5s] **Sma Chu**: Yep.
[949.2s] **Shaan Ahuja**: Yep.
[949.7s] **Sma Chu**: Absolutely.
[951.2s] **Andrew Foong**: Nice.
[951.8s] **Andrew Foong**: How are you looking on your site?
[952.9s] **Andrew Foong**: Spa?
[954.8s] **Sma Chu**: I'm still auditing and this is where I'm finding issues on my end.
[959.2s] **Sma Chu**: But I think I have most the logic actually done now.
[965.3s] **Sma Chu**: And this is sort of where I was mentioning to you Sean before that.
[968.5s] **Andrew Foong**: Like.
[970.6s] **Sma Chu**: The fix of making sure that every bundle is actually, actually has like component skus in them.
[978.5s] **Sma Chu**: Saves me from having to do some of these, like, workarounds that I'm doing.
[981.9s] **Shaan Ahuja**: Yeah.
[982.4s] **Sma Chu**: But right now what I'm doing is I'm in the process of actually just checking my numbers versus the.
[988.4s] **Sma Chu**: The last month.
[991.7s] **Shaan Ahuja**: Yeah, understood that this is going to help a lot.
[993.6s] **Shaan Ahuja**: And there's, you know, high urgency to getting it fully ready for you to.
[997.9s] **Andrew Foong**: Cut over.
[1001.1s] **Shaan Ahuja**: In terms of stand up.
[1002.7s] **Shaan Ahuja**: What time works for you guys?
[1004.0s] **Shaan Ahuja**: We're very flexible.
[1005.6s] **Shaan Ahuja**: I have 9am to 9:15 locked and loaded in my calendar, but let me know.
[1010.9s] **Sma Chu**: Okay.
[1012.2s] **Andrew Foong**: I think tomorrow I have a meeting from 8:30 to 9:30 with Mateo for some things.
[1018.9s] **Andrew Foong**: So do you have 9:30 tomorrow?
[1022.0s] **Sma Chu**: Yes, I could do that as well.
[1025.3s] **Andrew Foong**: Great.
[1025.5s] **Andrew Foong**: Let's just do 9:30 the rest of the week.
[1027.8s] **Shaan Ahuja**: Yeah, 9:30.
[1029.2s] **Shaan Ahuja**: First of the week.
[1031.3s] **Shaan Ahuja**: Awesome.
[1032.5s] **Alex Rakestraw**: I'm flagging that.
[1033.7s] **Alex Rakestraw**: We are all on a discovery call.
[1036.0s] **Alex Rakestraw**: 9:30 on Thursday.
[1038.2s] **Sma Chu**: Okay.
[1040.6s] **Andrew Foong**: Can you check my calendar real quick?
[1041.9s] **Andrew Foong**: I'm driving.
[1042.4s] **Andrew Foong**: We can do Thursday.
[1043.2s] **Andrew Foong**: We'll schedule Thursday after.
[1045.0s] **Shaan Ahuja**: Cool.
[1045.6s] **Shaan Ahuja**: Okay, cool.
[1046.6s] **Shaan Ahuja**: Well, we have to stand up tomorrow and then I'll send it in slack.
[1050.2s] **Sma Chu**: Yeah.
[1050.6s] **Sma Chu**: Okay, cool.
[1051.2s] **Andrew Foong**: We can schedule Thursday.
[1053.6s] **Andrew Foong**: How's it going?
[1054.8s] **Andrew Foong**: Friday?
[1055.1s] **Sma Chu**: We could do the half hour before.
[1056.7s] **Andrew Foong**: We could do nine.
[1062.0s] **Alex Rakestraw**: Oh, on nine.
[1062.7s] **Shaan Ahuja**: Okay, cool.
[1063.4s] **Andrew Foong**: Thursday.
[1063.7s] **Andrew Foong**: Thursday.
[1064.0s] **Andrew Foong**: Thursday.
[1064.2s] **Andrew Foong**: Thursday.
[1064.6s] **Andrew Foong**: Thursday.
[1065.2s] **Shaan Ahuja**: Yeah.
[1065.6s] **Sma Chu**: So before the call, he's free.
[1070.1s] **Shaan Ahuja**: Cool.
[1072.0s] **Shaan Ahuja**: Should I just come in office for that?
[1074.0s] **Shaan Ahuja**: It's literally a minute away from my house and I can just go to work after.
[1081.7s] **Andrew Foong**: Is that Thursday?
[1083.0s] **Shaan Ahuja**: Yes, this is on one.
[1085.1s] **Shaan Ahuja**: Yeah.
[1085.5s] **Shaan Ahuja**: Thursday.
[1087.4s] **Andrew Foong**: I will be planning to work from home on Thursday, but if you would rather do it in person, I can do that also.
[1095.2s] **Shaan Ahuja**: Up to you.
[1095.8s] **Shaan Ahuja**: I don't want to change your schedule, so.
[1098.1s] **Shaan Ahuja**: Okay, cool.
[1099.7s] **Andrew Foong**: Let's chat Wednesday about that.
[1101.7s] **Shaan Ahuja**: Awesome.
[1102.9s] **Shaan Ahuja**: All right.
[1104.5s] **Shaan Ahuja**: Thanks for the call.
[1106.4s] **Andrew Foong**: Yeah, thank you, guys.
[1108.1s] **Andrew Foong**: You guys just got me fired up and pumped up because felt like a war room.
[1116.1s] **Andrew Foong**: If we need anything from each other today or over the next few days, just straight huddles.
[1122.9s] **Andrew Foong**: Let's just call each other.
[1126.6s] **Andrew Foong**: All right.
[1127.9s] **Shaan Ahuja**: Love it.
[1128.8s] **Andrew Foong**: Cool.
[1129.2s] **Andrew Foong**: Thank you, gents.
[1129.9s] **Shaan Ahuja**: We'll close it out.
[1130.8s] **Shaan Ahuja**: Yep.
[1131.2s] **Shaan Ahuja**: Cool.
[1131.5s] **Shaan Ahuja**: Yeah.
[1131.9s] **Andrew Foong**: All right, Lock and load.
[1133.5s] **Andrew Foong**: See ya.
[1134.3s] **Shaan Ahuja**: See ya.
