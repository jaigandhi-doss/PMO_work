# Eight Sleep SKU & Data Cleanup Quick Update

_Date: 2025-11-03T17:15:00.000Z_

## Speakers
- Shaan Ahuja (id: 0)
- Shaan Ahuja (id: 1)
- Andrew Foong (id: 2)

## Transcript

[81.0s] **Shaan Ahuja**: Hey sma.
[83.8s] **Shaan Ahuja**: How'S it going?
[86.0s] **Shaan Ahuja**: Staying alive.
[87.5s] **Shaan Ahuja**: Sma, are you still in China?
[90.3s] **Andrew Foong**: China?
[91.4s] **Shaan Ahuja**: Weren't you.
[92.0s] **Shaan Ahuja**: Didn't you take like a 12 hour flight recently?
[94.7s] **Andrew Foong**: Yeah, it's a.
[95.6s] **Andrew Foong**: To Brazil.
[96.9s] **Shaan Ahuja**: Oh, that's right.
[98.5s] **Shaan Ahuja**: Sorry.
[98.9s] **Shaan Ahuja**: Every.
[99.2s] **Shaan Ahuja**: Every time someone from aidslave talks about taking a long flight, I just assume it's going to China.
[103.5s] **Shaan Ahuja**: Yeah, Spot's gonna.
[105.2s] **Shaan Ahuja**: It's gotta fix all the data issues that Shenzhen, right?
[109.8s] **Andrew Foong**: You gotta go to the source.
[111.5s] **Shaan Ahuja**: Exactly.
[112.0s] **Shaan Ahuja**: You're sending the stormtroopers over there.
[115.1s] **Andrew Foong**: Wait, I'm a stormtrooper?
[117.1s] **Shaan Ahuja**: No, no, you're just the data guy.
[118.9s] **Shaan Ahuja**: But you know.
[120.3s] **Andrew Foong**: Wow.
[121.1s] **Andrew Foong**: Wow.
[121.5s] **Andrew Foong**: I just got told I'm a stormtrooper.
[123.0s] **Andrew Foong**: I can't even hit a.
[127.5s] **Shaan Ahuja**: That'S corner.
[130.9s] **Shaan Ahuja**: I, I thought you were, I thought you were keyed on like SMA's costume being a stormtrooper and you got, you got some photo that I didn't see.
[138.7s] **Shaan Ahuja**: No.
[139.1s] **Shaan Ahuja**: No.
[140.7s] **Shaan Ahuja**: Hey Andrew.
[142.2s] **Andrew Foong**: Good morning.
[142.8s] **Andrew Foong**: How's it going?
[143.9s] **Shaan Ahuja**: Good morning.
[145.9s] **Shaan Ahuja**: I can give you kind of the lowdown of our plan for today and we can kind of just jump right into it.
[152.4s] **Shaan Ahuja**: So the I know top priority is of course having our data being perfect so we can run our integrations to prod.
[162.8s] **Shaan Ahuja**: So supply side, we did our full sweep.
[165.4s] **Shaan Ahuja**: We finished that on Friday.
[166.9s] **Shaan Ahuja**: Everything is looking good and we have 100% completeness.
[170.4s] **Shaan Ahuja**: There are two things that we still have open for the data.
[175.0s] **Shaan Ahuja**: The data sweep.
[175.8s] **Shaan Ahuja**: And I know this has been taking longer than we want, but we're sprinting as much as we can on it.
[181.1s] **Shaan Ahuja**: It's the demand SKU backfill you saw me talking about like some of the stripe and Medusa attributes.
[188.5s] **Shaan Ahuja**: So working that out over Slack.
[190.9s] **Shaan Ahuja**: But the plan is to get to full demand SKU completeness and then also relooking at bundle components and doing a final audit to make sure that we don't have any duplicate components which we, which we saw today.
[206.6s] **Shaan Ahuja**: And then also I want to push for getting the integrations production ready today.
[214.1s] **Shaan Ahuja**: But just knowing kind of like the trial and error of working back and forth with Bob and team with some of these SKU mapping integrations, I would say tomorrow is a really realistic timeline for that to be able to switch over.
[227.6s] **Shaan Ahuja**: So that's where we're at with our progress.
[231.9s] **Shaan Ahuja**: And yeah, other than data cleanup and integrations, we're really excited for the scoping call with Tony today.
[240.5s] **Andrew Foong**: Is there anything that's maybe a blocker concerning right now?
[247.1s] **Andrew Foong**: I can see Armando's question in the or like redirect in DOS web integration Like I would not be the best person to ask these questions, but direct this to people who have context on plan creation.
[259.0s] **Andrew Foong**: So it looks like he redirected the subscription stuff over to Alana.
[263.4s] **Andrew Foong**: I feel like those subscriptions aren't physical products.
[266.6s] **Andrew Foong**: Maybe like that one isn't super important.
[268.8s] **Shaan Ahuja**: Yeah.
[269.2s] **Shaan Ahuja**: None of this is matter.
[271.4s] **Andrew Foong**: Okay.
[271.9s] **Andrew Foong**: Yeah, it's just.
[273.4s] **Shaan Ahuja**: It's just knowing the how the metadata for stripe and ship is used because I don't want to like miss out on an attribute and cause an issue downstream.
[282.6s] **Andrew Foong**: Okay.
[283.8s] **Andrew Foong**: What about the Jackie, Tony, Vivian heavy thing?
[290.2s] **Shaan Ahuja**: Like we said before, it's like something we should do but it's not going to block us from, you know, having.
[295.4s] **Shaan Ahuja**: It's not going to block SMA from any reporting.
[297.8s] **Shaan Ahuja**: These are just like the 300 SKUs which are either really old or really new and we don't have version data on it.
[304.8s] **Andrew Foong**: Okay.
[305.4s] **Shaan Ahuja**: Yeah, but like what'd you say?
[310.7s] **Andrew Foong**: Do we have shipments for those?
[313.4s] **Shaan Ahuja**: I believe we.
[315.6s] **Shaan Ahuja**: Because we haven't caught these issues.
[318.1s] **Shaan Ahuja**: Right.
[318.4s] **Shaan Ahuja**: SMA or.
[320.6s] **Andrew Foong**: Yeah, if you haven't seen them from the lists that I've sent you, then I assume we have no shipments for it as of October.
[328.4s] **Andrew Foong**: Okay.
[329.1s] **Shaan Ahuja**: We can do a.
[329.9s] **Shaan Ahuja**: We can like look at the list.
[331.4s] **Andrew Foong**: I assume like 99.9% chance there's.
[335.5s] **Andrew Foong**: I don't know how it would have been missed.
[338.7s] **Andrew Foong**: Okay.
[339.7s] **Andrew Foong**: Yeah, let's just double check to make sure we don't have shipments for these ones because.
[346.5s] **Andrew Foong**: Seems odd that a pod 5A 17B hub, a 28 cover bundle in US would not have any shipments.
[359.0s] **Andrew Foong**: But maybe this is the new sensors.
[361.7s] **Andrew Foong**: So maybe.
[362.4s] **Andrew Foong**: But yeah, let's just do it sleeve on this one.
[366.4s] **Andrew Foong**: Just make sure there's no shipments for these guys.
[368.4s] **Shaan Ahuja**: I think the best way to do that is sma if you have an export of just like all the specific SKUs to use in October, September.
[376.5s] **Shaan Ahuja**: I can just quickly like do a diff.
[380.4s] **Andrew Foong**: I'm going to pull it together right now.
[382.1s] **Andrew Foong**: Okay, thanks.
[385.2s] **Shaan Ahuja**: Yep.
[386.9s] **Shaan Ahuja**: And then in terms of like integration progress, we still need to do like the mapping logic for prices.
[394.8s] **Shaan Ahuja**: But after we have that in, I'm ready to meet with Bob and Ryan and we can run through some tests on staging and.
[400.8s] **Shaan Ahuja**: And if everything looks good with them, we can move it over to prod.
[404.5s] **Shaan Ahuja**: I know Bob was really cautious about those like two way sync scenarios when information that shift diverges from dos.
[412.0s] **Shaan Ahuja**: So also just write up the plan for how we'll handle those.
[417.1s] **Andrew Foong**: Cool.
[417.8s] **Andrew Foong**: Sounds good.
[420.2s] **Shaan Ahuja**: But yeah, other than that, anything you want to discuss for the call with Tony or Should we just run it very similar to how we were doing the two previous calls?
[428.3s] **Andrew Foong**: I think we run out how we deal with two previous calls.
[431.3s] **Andrew Foong**: Like, this one's just going to be Tony's procurement process.
[435.7s] **Andrew Foong**: So I think, like, that's probably the biggest thing for us, to just have him tell us how he's doing it.
[441.2s] **Andrew Foong**: It sounds like there is no process today.
[442.8s] **Andrew Foong**: Like, there's no invoices or.
[445.2s] **Andrew Foong**: I mean, there are invoices, but there's no, like, system for it.
[447.7s] **Andrew Foong**: So feel like that's going to be, like.
[449.9s] **Andrew Foong**: In my.
[450.5s] **Andrew Foong**: My mind, how we want to do procurement is there is a system for purchase orders, a system for invoices, and it, like, automatically sends shipment notices to the three PLs through floodspork or something else, and we get, like, receipts from the three PLs.
[468.0s] **Shaan Ahuja**: Yeah.
[468.4s] **Shaan Ahuja**: I think it'd be really nice to just have, like, a visual diagram of the whole process today, which I'll build, like, during the call.
[475.3s] **Shaan Ahuja**: And I'm sure we'll notice, like, oh, pos Are sent over email and there's no document.
[480.1s] **Shaan Ahuja**: And we'll find some places where we can really add some structure.
[484.4s] **Andrew Foong**: Cool.
[485.1s] **Andrew Foong**: Cool.
[486.9s] **Shaan Ahuja**: All right.
[488.2s] **Shaan Ahuja**: Anything else?
[489.8s] **Andrew Foong**: And the last thing, Sorry.
[491.0s] **Andrew Foong**: Is once we feel like we're good with, like, when are we going to do the cutover with Bob and Ryan?
[499.5s] **Shaan Ahuja**: I want to meet with them today just to go over where we are, but I bet there's still going to be some open items.
[504.8s] **Shaan Ahuja**: I want to do it by tomorrow.
[506.4s] **Andrew Foong**: Okay, sounds good.
[507.7s] **Shaan Ahuja**: And I'll get.
[509.7s] **Andrew Foong**: You'll just reach out to them today and figure something out.
[512.2s] **Shaan Ahuja**: Yeah, exactly.
[513.5s] **Andrew Foong**: Sick.
[514.2s] **Andrew Foong**: Cool.
[514.6s] **Andrew Foong**: Perfect.
[515.3s] **Andrew Foong**: Thank you.
[516.3s] **Shaan Ahuja**: Yeah.
[516.7s] **Shaan Ahuja**: Thank you, guys.
[518.0s] **Shaan Ahuja**: We'll talk very soon.
[519.5s] **Andrew Foong**: Catch you all later.
[521.1s] **Shaan Ahuja**: See ya.
