# Eight Sleep SKU Mapping & Bundle Component Duplication Review

_Date: 2025-11-04T17:15:00.000Z_

## Speakers
- Shaan Ahuja (id: 0)
- Sma Chu (id: 1)
- Andrew Foong (id: 2)
- Shaan Ahuja (id: 3)

## Transcript

[37.0s] **Shaan Ahuja**: Hey Amanda.
[37.8s] **Shaan Ahuja**: Hey, how's it going?
[39.4s] **Shaan Ahuja**: Good.
[40.0s] **Shaan Ahuja**: I'm just banging my head against this one kind of discrepancy in the ship data and our data and hopefully we can get to an answer on this call.
[54.5s] **Shaan Ahuja**: Yeah, there was a lot of head banging on walls.
[61.7s] **Shaan Ahuja**: Figure out the data.
[64.6s] **Shaan Ahuja**: I can't bark.
[68.1s] **Shaan Ahuja**: Yeah, it's funny, it's like data cleanup is actually really cognitively intense sometimes.
[73.3s] **Shaan Ahuja**: Yeah.
[95.5s] **Shaan Ahuja**: Missing results category analysis.
[103.7s] **Shaan Ahuja**: Aha.
[123.2s] **Shaan Ahuja**: Yeah, I mean to articulate the problem to you, we have, we have about 166 SKUs.
[136.4s] **Shaan Ahuja**: I'll save the explanation for for now.
[139.7s] **Shaan Ahuja**: Hey Andrew.
[141.0s] **Sma Chu**: Hello.
[141.5s] **Andrew Foong**: How's it going?
[142.6s] **Shaan Ahuja**: Good, good.
[144.8s] **Shaan Ahuja**: Amanda and I are in data cleanup, the data cleanup trench as we've been in for the last couple days.
[153.0s] **Shaan Ahuja**: But we think we have, we see, we're seeing the light and there's this one misalignment between ship and dos and like from my perspective this is the last uncertainty here.
[168.8s] **Shaan Ahuja**: So hopefully we can figure it out either on this stand up or I can just huddle Bob about it because.
[176.4s] **Shaan Ahuja**: Nice.
[177.1s] **Andrew Foong**: Yeah, I want to say Bob is the authoritative source but I can see what I can do to help.
[183.9s] **Andrew Foong**: How many, what light at the end of the tunnel is this?
[186.6s] **Andrew Foong**: Because when I've done these before, it usually takes three light at the end of the tunnel before you get to the like you're actually out.
[194.5s] **Andrew Foong**: There's the first light of false hope, there's the second false light at the end of the tunnel, the Valley of Despair and then the third light at the end of the tunnel and you're hope free.
[206.4s] **Shaan Ahuja**: Okay.
[207.8s] **Shaan Ahuja**: At worst I think we're in the, the tunnel of despair.
[211.9s] **Shaan Ahuja**: So I think we're two out of three.
[215.7s] **Andrew Foong**: It's a good place to be because it means you're almost done.
[218.0s] **Shaan Ahuja**: Yes, yes, exactly.
[220.3s] **Shaan Ahuja**: So the major misalignment here is we have about 166 SKUs in the SKU mapping file which don't exist in the product variant export.
[234.4s] **Shaan Ahuja**: And this is what I was messaging you SMA about yesterday about.
[237.8s] **Shaan Ahuja**: Hey, were there any filters that we applied when taking product variants out of ship?
[243.8s] **Shaan Ahuja**: Some of these products, it makes complete sense why they were omitted, others do not.
[250.9s] **Shaan Ahuja**: So we have like we have supply side SKUs.
[255.3s] **Shaan Ahuja**: This makes sense that they, these aren't included.
[258.9s] **Shaan Ahuja**: But then we see customer facing.
[262.7s] **Andrew Foong**: You.
[262.8s] **Shaan Ahuja**: See customer facing SKUs and it's possible that these are meta skews, but in meta skus only meaning that they don't actually have, they're not a true demand demand skew.
[277.9s] **Shaan Ahuja**: However, when I'm like Searching in the typescript file, there's nothing that indicates whether or not something is a demands like whether something is only meta skew or if it's demand sku and a meta skew.
[293.5s] **Shaan Ahuja**: So I just want to hunt this down with, with Bob, because there's.
[299.6s] **Shaan Ahuja**: Yes, some of these look like they should absolutely exist in the product variant.
[305.6s] **Shaan Ahuja**: The product variant file.
[307.2s] **Shaan Ahuja**: And the only reason why like I'm spending so much time and being maniacal about this is because if we're expected to be the source of truth, I need to have like complete understanding why some of these things will be omitted.
[318.2s] **Shaan Ahuja**: And if they are omitted, do they simply just live in the meta sku table or do they exist somewhere else?
[327.6s] **Shaan Ahuja**: Does that make sense?
[328.4s] **Shaan Ahuja**: Or is there anything I can add more clarity on?
[340.7s] **Andrew Foong**: So it's like virtual inventory aliases.
[349.7s] **Andrew Foong**: Do you know why we use these?
[354.0s] **Andrew Foong**: It's just like you can fulfill anything from that pool, right?
[360.0s] **Shaan Ahuja**: Yeah.
[360.5s] **Shaan Ahuja**: So there's like two layers of translation.
[364.4s] **Shaan Ahuja**: There's.
[365.4s] **Shaan Ahuja**: With a single demand skew, you have multiple supply side skews that can be fulfilled by that one demand skew.
[371.2s] **Shaan Ahuja**: And then you have this second layer, this meta skew layer, which like internally we think is redundant and we don't actually need but to reach parity.
[383.4s] **Shaan Ahuja**: Right.
[383.7s] **Shaan Ahuja**: There's.
[384.5s] **Shaan Ahuja**: There's a meta skew that can be used maybe on, you know, multiple, multiple listings or like maybe there's a discount on the website where that meta skew is used, but it truly links to this demand skew and that root demand skew links to the supply side skus alias.
[403.1s] **Shaan Ahuja**: Yeah, it's another skew alias.
[405.7s] **Andrew Foong**: So one to many skew alias.
[409.5s] **Shaan Ahuja**: It's a one to many skew alias.
[411.8s] **Shaan Ahuja**: Yes.
[412.2s] **Shaan Ahuja**: Okay, this is what I thought the meta skews were originally.
[415.5s] **Shaan Ahuja**: And I saw a lot of meta skus that were like one to one relationships in the original file.
[420.1s] **Shaan Ahuja**: I was convinced that there was like, let's say under a hundred like demand skus that would just map out.
[426.2s] **Shaan Ahuja**: But it looks like there's even a distinction between the meta skews as we know them and then some of these like, you know, one to many relationships.
[434.8s] **Shaan Ahuja**: Got it.
[435.7s] **Shaan Ahuja**: Yeah.
[436.9s] **Shaan Ahuja**: And I would say the most difficult thing here too is in terms of the like types like here.
[443.7s] **Andrew Foong**: Actually here's.
[444.4s] **Andrew Foong**: So sorry, real quick.
[446.7s] **Shaan Ahuja**: The.
[447.0s] **Andrew Foong**: I think.
[447.5s] **Andrew Foong**: So the question is whether or not these need to be part of the DOS catalog, right?
[453.3s] **Shaan Ahuja**: That is part of the question, yes.
[455.7s] **Andrew Foong**: Okay, so let's start with that one first.
[457.6s] **Andrew Foong**: So my, like my hunch for this one is if it's going to.
[463.7s] **Andrew Foong**: If the meta SKU is going to appear in a inbound fulfillment shipment, or it's going to appear in an outbound shipment fulfillment, or it's going to appear in a stripe invoice, that it needs to be there because somehow you need to be able to bridge these together.
[483.9s] **Shaan Ahuja**: Yep.
[486.0s] **Andrew Foong**: Unless there's a way to get around it.
[489.5s] **Shaan Ahuja**: Yes, I agree.
[490.4s] **Shaan Ahuja**: And like, that's exactly why we have this meta skew.
[494.4s] **Shaan Ahuja**: We have this meta skew entity right now in dos.
[497.8s] **Shaan Ahuja**: But what's now confusing is we have some of these meta skus.
[504.0s] **Shaan Ahuja**: A meta skew can be a component or it can be an alias and there's no real way to see the difference in the typescript file.
[514.9s] **Shaan Ahuja**: And then the second piece that we need to reconcile is some of these Meta SKUs actually have a variant in ship, and even some of These supply side SKUs have variants while others do not.
[531.0s] **Shaan Ahuja**: So I also need to figure out what, what causes something to require variant versus what truly doesn't need a variant.
[541.9s] **Shaan Ahuja**: And I'm noticing, I'm noticing like the patterns across it's missing for some supply side skews, some demand or some meta skews and some things that I think should have a variant but do not.
[552.7s] **Shaan Ahuja**: So I think I just get on a slack or get on another huddle with Bob and go through each one.
[559.3s] **Andrew Foong**: I think one thing he's going to ask is like, how did you pull this data together that maps the supply sides for the variant?
[565.9s] **Andrew Foong**: I guess, like, where does that come from?
[568.6s] **Andrew Foong**: Is that from.
[572.1s] **Shaan Ahuja**: The data that I have to map the supply and variant sku?
[575.7s] **Shaan Ahuja**: I just took that directly from SKU mappings, the SKU mappings typescript file.
[579.9s] **Shaan Ahuja**: So I didn't originate from anywhere.
[582.3s] **Shaan Ahuja**: This is just the export from Snowflake.
[587.4s] **Andrew Foong**: Wait, so call me comes from Snowflake?
[590.0s] **Shaan Ahuja**: That's my ship table.
[591.5s] **Shaan Ahuja**: Yeah.
[591.8s] **Shaan Ahuja**: This is all from Snowflake.
[593.3s] **Andrew Foong**: From ship.
[594.0s] **Shaan Ahuja**: Okay.
[595.8s] **Andrew Foong**: From Alicia.
[598.6s] **Shaan Ahuja**: No, this is what?
[599.5s] **Shaan Ahuja**: Smile, help me pull.
[600.8s] **Andrew Foong**: Oh, okay, got it, got it.
[601.8s] **Sma Chu**: Yeah, I just pulled.
[602.6s] **Sma Chu**: I literally just grabbed the entire table and I handed it to him.
[606.0s] **Shaan Ahuja**: Yeah.
[607.9s] **Shaan Ahuja**: This report was conducted by Claude code by looking at this, the export, and then the original typescript file that we have.
[620.0s] **Andrew Foong**: Got it.
[620.7s] **Shaan Ahuja**: Okay, I'm diffing.
[625.9s] **Shaan Ahuja**: Yeah, I'm diffing these two files.
[629.3s] **Andrew Foong**: I see.
[630.4s] **Shaan Ahuja**: Yeah.
[630.9s] **Andrew Foong**: Oh yeah, Cool, that makes sense.
[634.0s] **Andrew Foong**: Yeah, I think as long as you tell Bob that one comes from like the SHIP database and it's going to be diff to this one, if that makes sense.
[644.5s] **Andrew Foong**: Yeah, we probably just need to get on A call with him.
[646.8s] **Shaan Ahuja**: Okay, cool.
[647.9s] **Shaan Ahuja**: I'll set that up like right now.
[651.5s] **Shaan Ahuja**: But the plan today is to test the ship and stripe.
[657.8s] **Shaan Ahuja**: Ship and stripe integrations.
[659.3s] **Shaan Ahuja**: Once I figure figure out this piece, Amanda and I are combing through the bundle components to complete that up.
[668.2s] **Shaan Ahuja**: And then also the demand side, like SKU completeness will be achieved today as well.
[674.6s] **Shaan Ahuja**: I think what still may take some time is we have those ask out to Jackie again, not blocking us, but, you know, necessary for completeness.
[682.6s] **Shaan Ahuja**: And then we still may need to loop Nick in to help us with some of those demand supply mappings.
[690.9s] **Sma Chu**: When you say combing up the bundle components, this includes my request right about the.
[697.4s] **Shaan Ahuja**: Exactly that.
[698.0s] **Sma Chu**: Probable duplications.
[698.9s] **Shaan Ahuja**: Okay, cool.
[699.7s] **Sma Chu**: Because right now that is I think the biggest blocker on the reporting end.
[705.8s] **Sma Chu**: I've said this probably to myself and to others like a million times now, but I think that's probably the only main thing that's still blocking me because at this point I'm now vetting shipment level data just to make sure that I'm doing accurate reporting.
[720.7s] **Sma Chu**: And right now that's basically causing me to over or under report for different product components.
[727.8s] **Shaan Ahuja**: Yep, that's.
[728.8s] **Shaan Ahuja**: That's the number one priority that Amanda and I have this morning is to just resolve all the duplications.
[734.4s] **Shaan Ahuja**: Okay.
[735.1s] **Sma Chu**: If you do need anything from me on that front, let me know.
[737.3s] **Sma Chu**: But otherwise I'm going to keep working downstream of that and fixing whatever isn't affected by it.
[745.0s] **Shaan Ahuja**: Okay.
[745.4s] **Shaan Ahuja**: Yeah, that makes complete sense.
[749.4s] **Shaan Ahuja**: Cool.
[750.9s] **Shaan Ahuja**: All right.
[751.3s] **Shaan Ahuja**: We will hunt down the dupes, we will hunt down the rationale and logic behind the product variant and SKU mappings cheat and then we will manifest and bring our integrations into reality with Bob and Ryan today.
[770.6s] **Shaan Ahuja**: Cool.
[771.4s] **Andrew Foong**: Amazing.
[772.9s] **Andrew Foong**: Anything I can help with right now?
[776.0s] **Shaan Ahuja**: No, Andrew, I think if I still am facing like confusion with how we want to reconcile ship and DOS data, I may just like set some time up with you and we can do like a working session, just brainstorm it out.
[791.1s] **Shaan Ahuja**: Yeah.
[791.6s] **Andrew Foong**: Okay, cool.
[792.9s] **Andrew Foong**: And then the Jackie thing I'm going to hold because I feel like we should focus on this instead of Jackie's.
[798.7s] **Andrew Foong**: Yeah, backfill.
[799.5s] **Andrew Foong**: Because that's not as important.
[801.0s] **Shaan Ahuja**: Yep.
[801.5s] **Shaan Ahuja**: And honestly like the supply side SKUs aren't really.
[804.5s] **Shaan Ahuja**: Other than the bundle components are in a really, really solid spot.
[808.6s] **Shaan Ahuja**: Like I would say it's.
[811.0s] **Shaan Ahuja**: I'll be surprised if we find any discrepancies from this point on.
[815.7s] **Shaan Ahuja**: After we find.
[816.7s] **Shaan Ahuja**: After we finish bundle components.
[818.6s] **Andrew Foong**: Nice.
[819.6s] **Andrew Foong**: The way I'm thinking about catalog also is like smallest reporting is going to be the main deliverable because that's like it flows into that and we don't have it flowing into any other systems yet because we need to build the procurement platform like for asleep.
[840.0s] **Andrew Foong**: Once we do do that, we can use that as an opportunity to also force some other people to get on the catalog and start using it because we have more momentum behind it too.
[851.5s] **Andrew Foong**: So I think like, if there are stragglers at the end and it's like a very small amount, we can also just like move on to phase two and use that to like whip people into shape.
[860.3s] **Shaan Ahuja**: Yeah, I completely agree.
[862.1s] **Shaan Ahuja**: Yes.
[862.5s] **Shaan Ahuja**: The catalog will be the input to procurement and definitely forcing function there.
[868.0s] **Shaan Ahuja**: Yeah.
[869.1s] **Shaan Ahuja**: Cool.
[869.5s] **Andrew Foong**: Sounds good.
[870.1s] **Andrew Foong**: Thank you so much.
[871.0s] **Shaan Ahuja**: All right.
[871.4s] **Shaan Ahuja**: Oh, and Andrew, one last thing.
[872.9s] **Shaan Ahuja**: Are you in tomorrow?
[875.5s] **Andrew Foong**: Oh, you know what?
[876.4s] **Andrew Foong**: Actually I am.
[879.4s] **Shaan Ahuja**: Amanda and I was.
[880.6s] **Shaan Ahuja**: We're thinking it'd be nice to come in and kind of have another Wednesday working session if it works with you.
[885.4s] **Shaan Ahuja**: And we can just go through all the open items.
[888.7s] **Shaan Ahuja**: Hopefully like there's none after today.
[890.9s] **Shaan Ahuja**: But just knowing how the last few days have gone, there's probably going to be some things that it'd be nice to work with you on.
[897.1s] **Shaan Ahuja**: Person on.
[899.0s] **Andrew Foong**: Yeah, absolutely.
[901.7s] **Andrew Foong**: Let me know how much time you want also.
[905.1s] **Andrew Foong**: And I will take some things off my calendar to make time for us.
[909.6s] **Shaan Ahuja**: Okay.
[910.1s] **Shaan Ahuja**: I think, I think a 45 minute session would just be good if that's possible.
[914.9s] **Shaan Ahuja**: But I think it actually helps to be in the.
[919.3s] **Shaan Ahuja**: In the room where everything happens and working from the office to just be fully impersonate sleep for the day.
[925.8s] **Andrew Foong**: Cool, Sounds good.
[927.2s] **Andrew Foong**: I have.
[928.2s] **Andrew Foong**: I'll send you some times that I'm free and we can use those and I'll block it off.
[932.8s] **Shaan Ahuja**: Okay, cool thing.
[934.6s] **Shaan Ahuja**: All right, we'll talk later.
[937.3s] **Shaan Ahuja**: Bye.
[938.4s] **Shaan Ahuja**: See you.
