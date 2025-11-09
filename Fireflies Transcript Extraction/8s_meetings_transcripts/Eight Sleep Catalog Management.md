# Eight Sleep Catalog Management

_Date: 2025-08-07T23:00:00.000Z_

## Speakers
- Andrew Foong (id: 0)
- Sma Chu (id: 1)
- Shaan Ahuja (id: 2)

## Transcript

[70.6s] **Andrew Foong**: How's it going?
[73.4s] **Sma Chu**: Also Thursday.
[74.1s] **Shaan Ahuja**: That feels like a Friday, which is rare usually Thursday.
[79.1s] **Shaan Ahuja**: All right.
[81.5s] **Andrew Foong**: So I actually don't have the full 30.
[83.5s] **Andrew Foong**: I'm sorry.
[84.3s] **Andrew Foong**: But maybe we can get started and finish early.
[87.9s] **Sma Chu**: Yeah, sure.
[89.2s] **Shaan Ahuja**: Do you know if it was.
[91.3s] **Shaan Ahuja**: Do you know if Small is going to join?
[93.5s] **Andrew Foong**: He said he would.
[94.3s] **Andrew Foong**: He might be running a little late.
[96.0s] **Andrew Foong**: I think he'll.
[97.1s] **Andrew Foong**: He catches up quickly.
[98.2s] **Andrew Foong**: We just get started.
[100.3s] **Sma Chu**: Okay, cool.
[101.4s] **Shaan Ahuja**: And how long do you have?
[102.2s] **Shaan Ahuja**: Do you have like 20 minutes?
[103.1s] **Shaan Ahuja**: 15.
[103.3s] **Shaan Ahuja**: How fast should I go?
[106.4s] **Andrew Foong**: Let's aim for 20.
[108.7s] **Andrew Foong**: Try from there.
[109.8s] **Andrew Foong**: All right, perfect.
[110.6s] **Sma Chu**: Thanks.
[111.1s] **Sma Chu**: Cool.
[112.0s] **Sma Chu**: Yep.
[112.5s] **Shaan Ahuja**: I'll show you how I'm thinking about this, Andrew.
[116.6s] **Shaan Ahuja**: While I know we're still deep in the discovery phase, I'm trying to put together a catalog master as we're having these conversations.
[125.8s] **Sma Chu**: Great.
[127.2s] **Shaan Ahuja**: In order to do that, I'm putting together this map of how these pieces fit together and there's a couple missing components I have.
[138.1s] **Shaan Ahuja**: I wanted to have this conversation just with you and Small because it's too detailed for the entire team.
[144.3s] **Sma Chu**: Yeah.
[145.7s] **Shaan Ahuja**: But maybe I can just.
[146.8s] **Shaan Ahuja**: I can walk through how I think it all fits together and you can tell me what's correct and what we need to refine.
[154.4s] **Shaan Ahuja**: Does that work?
[157.1s] **Sma Chu**: Okay, cool.
[157.7s] **Shaan Ahuja**: I'm going to start on the left with the SKU creation from Jackie's sheet.
[163.9s] **Shaan Ahuja**: From what I understand, we're creating all these different items and descriptions and we have different columns for each geo.
[171.6s] **Shaan Ahuja**: Each GEO gets their own SKU and their own upc.
[174.7s] **Shaan Ahuja**: And then that's converted into this supply side SKU product type mapping that Nick Baker owns.
[183.5s] **Shaan Ahuja**: And here's pretty much just like the flattened sku.
[186.7s] **Shaan Ahuja**: It's the flattened version of this.
[188.5s] **Sma Chu**: And this.
[189.1s] **Shaan Ahuja**: And this table is the first time we assign like the product type.
[195.3s] **Shaan Ahuja**: Is that correct?
[197.5s] **Andrew Foong**: Yeah, technically Nick Baker doesn't own that.
[200.2s] **Andrew Foong**: Technically we do for now.
[203.5s] **Sma Chu**: Okay.
[204.1s] **Shaan Ahuja**: And we, we being.
[205.8s] **Andrew Foong**: Because we want a better system.
[208.4s] **Sma Chu**: Yeah, yeah, yeah.
[211.4s] **Sma Chu**: Okay, cool.
[213.6s] **Shaan Ahuja**: And sma, you're part of the engineering team.
[215.4s] **Shaan Ahuja**: Is this the engineering team based in China or in the US or elsewhere?
[222.8s] **Andrew Foong**: So this specific sheet that you're.
[224.7s] **Andrew Foong**: You're pointing.
[225.3s] **Andrew Foong**: So the green frozen thing that you on the left is the China team runs that.
[231.1s] **Andrew Foong**: The thing is, as far as I'm aware, the only thing that maps these SKUs to these product types and these bundles is something that we are maintaining.
[241.7s] **Andrew Foong**: Which is more of the data team than the engineering team, Andrew.
[245.0s] **Andrew Foong**: I think that's appropriate to say.
[246.1s] **Sma Chu**: Right.
[247.6s] **Andrew Foong**: Is more of a data team than an engineering team.
[250.5s] **Andrew Foong**: Well, because we're the ones who own the sheet right now, technically, because we're just doing it for the cost for the.
[256.9s] **Andrew Foong**: Yeah, I'd say maybe I'd think about like this.
[259.5s] **Andrew Foong**: We own updating it for now because we built the automation.
[263.7s] **Andrew Foong**: But ideally, who owns the information is what I'd want to hear.
[268.1s] **Andrew Foong**: And who owns the information is there's like a today color and then a tomorrow color.
[272.9s] **Andrew Foong**: Yeah.
[273.5s] **Andrew Foong**: And like, who owns the information of like, what goes in each of the bundles is like, who do you think Spot, like Jackie.
[281.8s] **Andrew Foong**: I don't know.
[282.5s] **Andrew Foong**: Honestly, that's actually like, it's.
[284.7s] **Andrew Foong**: That's how bizarre it is to me.
[286.0s] **Andrew Foong**: Like.
[286.7s] **Andrew Foong**: Okay, so question mark for now.
[288.7s] **Andrew Foong**: Actually, you know what, for supply side.
[290.0s] **Andrew Foong**: For supply side, it should be.
[291.1s] **Andrew Foong**: It should be Chi 18.
[292.3s] **Andrew Foong**: It should be.
[293.6s] **Andrew Foong**: They are the originator of the information.
[296.4s] **Andrew Foong**: Yeah, yeah.
[297.0s] **Andrew Foong**: Supply side should be China team.
[298.6s] **Sma Chu**: Okay.
[299.6s] **Andrew Foong**: The demand side is where I confused about.
[305.1s] **Sma Chu**: Okay.
[307.2s] **Shaan Ahuja**: But it's still the data team who owns.
[310.4s] **Shaan Ahuja**: I guess how we're defining ownership is they're the ones who control how this table is structured and they're in charge of upkeeping it.
[320.0s] **Shaan Ahuja**: And that's the data team right now, right?
[322.0s] **Sma Chu**: Correct.
[322.4s] **Andrew Foong**: Yeah, yeah, absolutely.
[323.6s] **Andrew Foong**: As if like this entire sheet is purely driven on by us so that we can actually do contribution margin calculation.
[333.5s] **Sma Chu**: Got it.
[334.0s] **Sma Chu**: Okay.
[334.4s] **Andrew Foong**: Our thinking is like, given the sheet on the left, there should be some unified consolidated way where these are just the same fricking things.
[343.9s] **Shaan Ahuja**: Absolutely.
[345.9s] **Shaan Ahuja**: And it's almost like the ability to view this table in this format.
[350.9s] **Shaan Ahuja**: And I mean, I think the big, the biggest struggle is the ergonomics of entering data from the China manufacturing team and ensuring that IT one is clean, but also matches as it fits with Jackie's process.
[365.9s] **Andrew Foong**: Yeah, I mean, in a way this is.
[369.2s] **Andrew Foong**: Again, this is.
[372.2s] **Andrew Foong**: I think Nick Baker will have many other opinions when we talk to him, but, you know, everything that we're talking about right now, everything we're talking about right now is reasonably comprehensive sounding because it is in from the perspective of the data team representing finance.
[387.2s] **Andrew Foong**: And so everything here is purely for reporting purposes.
[390.8s] **Andrew Foong**: And this is hodgepodge together from a bunch of different systems that we've inherited and are trying to not like, do an enormous amount of like refactoring when we could be talking to people like you and seeing if like, you know, you have much better opinions on how it should be run.
[407.2s] **Sma Chu**: Exactly.
[407.8s] **Sma Chu**: Yeah.
[408.4s] **Shaan Ahuja**: And this is us trying to get a lay of the land of where all this data is coming from, what the current translations are, and how are we going to build our ultimate master catalog.
[419.6s] **Shaan Ahuja**: Where you can slice by region, by product types, by bundle, by sales channel, and so on.
[427.3s] **Shaan Ahuja**: So I'm just trying to understand, to continue to go through these sheets, this International customs tariff, duty rates.
[434.5s] **Shaan Ahuja**: I see the product types tie here.
[437.6s] **Shaan Ahuja**: And the point of this sheet is just to.
[443.4s] **Shaan Ahuja**: This is an input to Flexport, correct?
[446.9s] **Andrew Foong**: It ties in with Flexport.
[448.3s] **Andrew Foong**: Yes, it will, basically.
[451.6s] **Andrew Foong**: So at the highest level, in terms of, like, the Flexport piece, if you're trying to draw, like, an ERV of this, basically it's like you have.
[459.0s] **Andrew Foong**: Again, this is.
[460.1s] **Andrew Foong**: I cannot stress this enough.
[461.2s] **Andrew Foong**: This is our perspective, which is not operational, but we have Flex port data that.
[467.8s] **Andrew Foong**: So shipments.
[468.9s] **Andrew Foong**: And shipments have Items that have SKUs that we need to associate product types with.
[474.6s] **Andrew Foong**: Yeah, shipments also have regions.
[476.1s] **Andrew Foong**: Shipment items also have regions.
[477.6s] **Andrew Foong**: And so we basically tie what you just saw on the tariff sheet back to Flexport on the product type and the region over a course of time so that we can figure out for that period of time what was the tariff rate, the duty rate, et cetera.
[494.8s] **Sma Chu**: Mm.
[497.5s] **Sma Chu**: Yeah, that makes sense.
[499.3s] **Sma Chu**: Okay.
[499.7s] **Sma Chu**: Okay.
[500.1s] **Shaan Ahuja**: Yeah, 100%.
[501.6s] **Shaan Ahuja**: And these tariff rates are tied.
[505.3s] **Shaan Ahuja**: Yes.
[505.6s] **Shaan Ahuja**: Okay.
[505.9s] **Shaan Ahuja**: To Flex part, I want to understand, is this an input, an output, or just a reference table?
[511.2s] **Shaan Ahuja**: How is this able to use?
[513.0s] **Andrew Foong**: Yeah, this is where, like, someone hears about the policy change or the.
[520.5s] **Andrew Foong**: This is very new, by the way.
[521.8s] **Andrew Foong**: Like, this is.
[523.2s] **Andrew Foong**: This is also data team that technically manages it.
[527.9s] **Andrew Foong**: This is something that somebody like Nick Baker would help inform in terms of, like, providing us with, like, rates.
[536.9s] **Sma Chu**: Got it.
[537.4s] **Andrew Foong**: Or given.
[539.0s] **Andrew Foong**: Or given product codes.
[542.8s] **Andrew Foong**: So again, the only place that this is used is in data engineering processes that ultimately result in automated reporting for finance and accounting.
[553.1s] **Sma Chu**: Yes, got it.
[558.1s] **Shaan Ahuja**: Okay, that makes a lot of sense.
[561.8s] **Shaan Ahuja**: And then how does this.
[563.9s] **Shaan Ahuja**: This table tie into Flexboard?
[566.9s] **Shaan Ahuja**: Because we bundle these products.
[568.7s] **Shaan Ahuja**: Correct.
[569.9s] **Sma Chu**: And.
[570.3s] **Andrew Foong**: Yeah, so.
[571.6s] **Andrew Foong**: So this is where if you actually go to the unbundling table.
[578.3s] **Shaan Ahuja**: Yeah, I have that right over here.
[580.2s] **Andrew Foong**: That actually should probably move more to the left to where.
[584.7s] **Andrew Foong**: Because eventually, so the product type joins the product type, all that stuff, blah, blah, blah.
[591.3s] **Andrew Foong**: It basically happens after these two, I think, for now, at least.
[598.2s] **Andrew Foong**: And then the unbundling, the tariff, the allocation piece joins actually two product components and bundles.
[609.1s] **Andrew Foong**: So what I mean by that is, in purely technical terms, we have these SKUs that are really arrays of other SKUs.
[617.3s] **Sma Chu**: Right.
[618.3s] **Andrew Foong**: And so in order to assign cost, right.
[620.6s] **Andrew Foong**: If I have three items inside a bundle that all have equal volume and weight, then I can assign a third of the shipment cost or the tariff costs to each of them or something.
[631.8s] **Andrew Foong**: Like that, the idea.
[633.7s] **Andrew Foong**: Yeah, this is, this is like a, this is a lot of, this is stuff that like we, and to save Andrew some shame, I've hacked together basically in the name of contribution margin reporting and like basically the, the, the version that you're seeing.
[651.9s] **Andrew Foong**: That table was a case statement in a SQL query that I tried to, I'm trying to make more practical.
[663.1s] **Shaan Ahuja**: Yeah, I, I know the game.
[664.9s] **Shaan Ahuja**: I worked, I was in supply chain analytics at a medical advice company, so totally understand the, the life there.
[673.5s] **Shaan Ahuja**: Okay, so what's confusing to this, what's confusing about this table to me is the structure of the pods, the base.
[685.0s] **Andrew Foong**: Yeah, that's all I see.
[686.3s] **Andrew Foong**: Useless.
[687.7s] **Andrew Foong**: All you really need is product type and products and then products gets read in as an array that then ultimately will explode once everything has been calculated at the product type level correctly.
[700.2s] **Andrew Foong**: Sorry, I shouldn't have even shown that part.
[703.3s] **Andrew Foong**: Yeah, yeah, to be honest with you, a lot of columns in here.
[709.2s] **Andrew Foong**: There's a lot of columns in here that are useless.
[713.0s] **Shaan Ahuja**: It's like metadata that people use for readability.
[715.8s] **Andrew Foong**: Yes.
[716.4s] **Andrew Foong**: Yeah.
[716.8s] **Andrew Foong**: There's things in here that I like.
[718.6s] **Andrew Foong**: The commodity codes, for example, on the table on the left.
[722.1s] **Andrew Foong**: Technically that's not used in any sort of calculation, but it is important as a reference point for the team that is going to put in.
[734.5s] **Andrew Foong**: Eventually somebody's going to want to tie the rates to commodity codes so that we don't have to like do this other weird ass thing that's happening here.
[743.7s] **Andrew Foong**: And the reason some of those commodity codes are blank is because I sat down with our supply chain director and he's like, yeah, these are basically the same thing.
[751.1s] **Andrew Foong**: And I didn't bother copying the commodity codes.
[753.4s] **Andrew Foong**: So like, yeah, yeah, here's some replies.
[757.9s] **Shaan Ahuja**: Yes, we, we get it too.
[760.2s] **Shaan Ahuja**: And some, some of these decisions like make the queries simpler and you know, you don't have to reference.
[765.9s] **Shaan Ahuja**: Yeah, so that makes sense.
[769.0s] **Shaan Ahuja**: Okay, and then, so in terms of entering data into Flexport, I understand it's, it's the China team is doing this and they're taking these products.
[784.0s] **Andrew Foong**: No, they don't touch this at all.
[786.1s] **Shaan Ahuja**: They don't touch that at all.
[787.4s] **Shaan Ahuja**: So what are they using to input into flexport?
[790.5s] **Andrew Foong**: They use SKUs and product names.
[793.1s] **Shaan Ahuja**: Say they use these.
[794.4s] **Sma Chu**: SKUs.
[795.7s] **Sma Chu**: Yep.
[796.1s] **Andrew Foong**: And then the name that you see on the very left, like in the very left column here, right here, they'll, they'll.
[804.7s] **Andrew Foong**: Yeah, these descriptions and the item name, those first two columns basically get thrown into Flex port, but there's no consistency behind it.
[813.5s] **Shaan Ahuja**: And when you Say no consistency.
[815.1s] **Shaan Ahuja**: You mean like there's different people entering this?
[817.3s] **Shaan Ahuja**: So sometimes they do the full thing, other times not.
[821.0s] **Andrew Foong**: They don't know exactly who is entering it, to be frank.
[824.8s] **Andrew Foong**: But what I do know is that sometimes we get normal looking SKUs like you know, 11 06, blah blah, blah.
[831.0s] **Andrew Foong**: But then other times we'll get pillow and then sometimes I won't get a skew at all.
[837.4s] **Andrew Foong**: It'll just be like there's like SKU somehow can be null and flex for it.
[840.8s] **Andrew Foong**: Which I was like, okay, well I'm.
[843.0s] **Shaan Ahuja**: Telling you it's one person.
[844.7s] **Shaan Ahuja**: It's one or two people.
[845.8s] **Andrew Foong**: If it's one person, that person has definitely made my life and other people's lives harder because they're just throwing shit into flexport.
[853.7s] **Sma Chu**: Yeah.
[854.4s] **Shaan Ahuja**: Do we, do you have examples of Flexport data?
[858.4s] **Andrew Foong**: Yeah, I can, I can get you, I can give you some Flexport data.
[861.1s] **Andrew Foong**: Okay, I'll add it to the sheet.
[863.5s] **Sma Chu**: Okay, nice.
[864.9s] **Andrew Foong**: For whatever it's worth there.
[866.1s] **Andrew Foong**: It's, it's the.
[870.2s] **Andrew Foong**: I'll get you some sample data.
[871.5s] **Andrew Foong**: But the ERD for it basically is what's.
[875.3s] **Andrew Foong**: We use fivetran as our ELT snowflake and so fivetran has an ERD that's even more helpful.
[883.9s] **Andrew Foong**: But you can kind of see how like this ends up going back to just basically denormalizing everything onto the SKU level that then ties back to Flexport shipments that have SKUs, shipment items that have SKUs and then you explode those items into their respective sub products.
[901.2s] **Sma Chu**: Yeah.
[904.0s] **Shaan Ahuja**: Is the most atomic unit though, the most atomic unit is this skew, right?
[909.1s] **Shaan Ahuja**: Or does it go.
[909.9s] **Andrew Foong**: No, that's what I'm saying.
[911.4s] **Andrew Foong**: The most atomic unit is actually a SKU and a product of which is not product in itself.
[916.6s] **Andrew Foong**: If you go back to the, to the allocation or the bundling.
[920.5s] **Andrew Foong**: You pasted it in.
[922.2s] **Andrew Foong**: Yeah, right there.
[923.5s] **Andrew Foong**: So if you join product type back to SKU right on the, on the top table and then you join and then you get products with that, right?
[933.0s] **Sma Chu**: Yes.
[933.6s] **Andrew Foong**: Then, then SKU will now have an array associated with each of them with all the products associated with that.
[940.4s] **Andrew Foong**: And then you explode that out.
[944.7s] **Sma Chu**: Okay.
[945.4s] **Shaan Ahuja**: And so.
[946.2s] **Shaan Ahuja**: Oh, so you're saying like this is.
[949.0s] **Andrew Foong**: The product type here joins the product type in the table slightly not the frozen one, but the one that has blue and yellow color now.
[958.8s] **Sma Chu**: Okay, okay, cool.
[959.8s] **Sma Chu**: Yeah.
[960.2s] **Andrew Foong**: So you're, so you're going to join here.
[962.6s] **Shaan Ahuja**: So I join products Pod Tech Bundle.
[967.2s] **Andrew Foong**: Yes.
[967.6s] **Andrew Foong**: And then.
[969.7s] **Andrew Foong**: Yes, but now like.
[972.2s] **Andrew Foong**: Okay, so you see how products in Tech Bundle in The.
[975.3s] **Andrew Foong**: In the.
[975.8s] **Andrew Foong**: In the thing below.
[977.8s] **Sma Chu**: Mm.
[979.5s] **Andrew Foong**: So there's only one item in that array for the first many situations, but by the time you get down to ultra bundle, right.
[987.1s] **Andrew Foong**: There's going to be three items in that array, pod, base and blanket.
[990.5s] **Andrew Foong**: Now that will get joined to that as an array, which then will get exploded.
[994.7s] **Andrew Foong**: So if you have SKU 1000, blah, blah, blah, that is an ultra bundle that will get split into three rows with costs allocated appropriately.
[1004.3s] **Sma Chu**: Got it.
[1004.7s] **Andrew Foong**: Or POD based in blanket.
[1006.7s] **Andrew Foong**: That's why I'm saying technically the SKU seems like an atomic unit, but really, because SKUs are bundles, they need to be unbundled, which means there's like a.
[1014.2s] **Andrew Foong**: You can imagine there's a composite index, basically, that you have of like SKU and like product.
[1020.1s] **Shaan Ahuja**: Yes.
[1021.8s] **Shaan Ahuja**: And then you're pretty much flattening the whole.
[1023.9s] **Shaan Ahuja**: Whole thing.
[1024.4s] **Andrew Foong**: Exactly.
[1024.9s] **Shaan Ahuja**: To get all the permutations and all the arrays.
[1028.4s] **Shaan Ahuja**: And that's showing you, like, if I were to think of eight Sleep as a.
[1033.7s] **Shaan Ahuja**: The physical products and components that make up eight Sleep, we want to look at.
[1038.3s] **Shaan Ahuja**: Is it the blanket or is it.
[1040.2s] **Shaan Ahuja**: Is it the pod?
[1041.4s] **Shaan Ahuja**: Is the pod made up of.
[1042.9s] **Shaan Ahuja**: So the pod is made up of, like, the hub and the grid.
[1046.3s] **Shaan Ahuja**: I want to look at the actual components.
[1048.4s] **Sma Chu**: Right.
[1049.9s] **Sma Chu**: But.
[1050.3s] **Andrew Foong**: But typically speaking, they're, They're.
[1053.9s] **Andrew Foong**: They're typically atomic components that are sellable from, from our perspective, from finance and accountants perspective, there are some things on here, like the disinfectant cartridges that are technically, like, sellable, but they are atomic in the sense that, like, they're.
[1070.5s] **Andrew Foong**: They're not part.
[1071.9s] **Andrew Foong**: They're.
[1072.9s] **Andrew Foong**: They're not part of anything else.
[1074.4s] **Andrew Foong**: We don't sell it, but we.
[1075.7s] **Andrew Foong**: It costs us money so that people can use it appropriately.
[1080.1s] **Sma Chu**: Okay, got it.
[1082.0s] **Sma Chu**: That makes sense.
[1086.2s] **Shaan Ahuja**: And so this is what this, like, composite is what we typically want to do reporting on.
[1092.0s] **Andrew Foong**: Technically, you don't even need the product type.
[1093.9s] **Andrew Foong**: You just need the product and the sku.
[1096.5s] **Andrew Foong**: But yeah, if you have the sku, then you have the product type.
[1100.4s] **Sma Chu**: Yeah.
[1101.2s] **Sma Chu**: Okay.
[1101.8s] **Shaan Ahuja**: This is just used to, like, join these two values together.
[1104.6s] **Andrew Foong**: Exactly.
[1105.6s] **Sma Chu**: Yeah.
[1107.4s] **Andrew Foong**: And this is a setup that again, as far as I'm aware, is mostly only.
[1115.0s] **Andrew Foong**: The only situation I'm aware of that's using these sheets is our process.
[1119.0s] **Andrew Foong**: We inherited this.
[1120.2s] **Andrew Foong**: Which is why I am also, like, I'm not even clear why there's a product type like this in terms of distinction.
[1125.8s] **Andrew Foong**: Like, if it was for reporting, I don't know where that reporting exists.
[1131.2s] **Andrew Foong**: But yeah, like, clearly some way, somehow, like, you should be able to unify a lot of this crap into the same thing.
[1139.8s] **Shaan Ahuja**: Yeah, yeah.
[1141.3s] **Andrew Foong**: And I think from a reporting perspective, like, smart knows who to connect us to.
[1146.4s] **Andrew Foong**: But Sandy and Alicia are going to be the owners.
[1148.9s] **Andrew Foong**: And I imagine that if we can do stuff for Alicia at like you have a gap accounting level, then finance or Sandy can also do what she needs.
[1157.0s] **Andrew Foong**: Because gap accounting is probably like the finest grain detail that we need.
[1160.5s] **Shaan Ahuja**: Yeah, yeah, for now.
[1161.7s] **Andrew Foong**: We're definitely used for now at least.
[1163.0s] **Andrew Foong**: Yeah.
[1163.9s] **Andrew Foong**: Because what's not even included in here right now is.
[1167.8s] **Andrew Foong**: And I, like, I've literally been working on this the last like few days, which is these products that you're seeing are finance specific.
[1177.3s] **Andrew Foong**: There's like an accounting version of it that would potentially decouple further.
[1184.1s] **Andrew Foong**: So like a base.
[1185.1s] **Andrew Foong**: A base would get broken down into like different base parts and then accessories to a base.
[1191.4s] **Andrew Foong**: For example.
[1192.7s] **Shaan Ahuja**: Yeah, it's like just, just layers of unbundling.
[1198.5s] **Shaan Ahuja**: See, if you're bundle.
[1199.4s] **Andrew Foong**: Exactly.
[1200.2s] **Sma Chu**: If you're.
[1200.8s] **Sma Chu**: Yeah.
[1201.8s] **Shaan Ahuja**: And then remind me, Alicia is on.
[1204.6s] **Shaan Ahuja**: She's on the finance side or she on the accounting side.
[1207.6s] **Sma Chu**: Accounting.
[1209.0s] **Sma Chu**: Okay.
[1209.5s] **Shaan Ahuja**: And then Sandy.
[1210.4s] **Andrew Foong**: Sandy is finance.
[1211.6s] **Sma Chu**: Yeah.
[1212.0s] **Sma Chu**: Okay, got it.
[1213.4s] **Andrew Foong**: So like those are two that are like output customers, like input customers or need to use the system.
[1218.0s] **Andrew Foong**: I think like Jackie Nick Baker.
[1222.0s] **Andrew Foong**: And we take Bob out of the picture, he'll be super happy.
[1226.8s] **Sma Chu**: Yeah, yeah.
[1228.8s] **Sma Chu**: Cool.
[1229.1s] **Andrew Foong**: I'm so sorry, I gotta run.
[1230.8s] **Andrew Foong**: But I think small probably can help with any other questions you might have.
[1236.4s] **Sma Chu**: Yeah, I got it.
[1239.2s] **Andrew Foong**: Okay, cool.
[1241.0s] **Andrew Foong**: I got more time too, so.
[1242.6s] **Sma Chu**: Okay, cool.
[1245.5s] **Andrew Foong**: All right, thank you.
[1246.1s] **Shaan Ahuja**: Thank you.
[1247.4s] **Shaan Ahuja**: In terms of these report reports sma that Alicia and Sandy create, do we have examples of those?
[1254.7s] **Shaan Ahuja**: Just to see the end product.
[1257.3s] **Andrew Foong**: Yeah, I can send you over something.
[1260.0s] **Shaan Ahuja**: Okay, great.
[1261.1s] **Andrew Foong**: Actually, I can just give you a specific example.
[1263.0s] **Andrew Foong**: I can add it to the sheet right now.
[1265.5s] **Sma Chu**: Sure.
[1281.2s] **Andrew Foong**: So I'm in.
[1281.7s] **Andrew Foong**: I'm going to add it to the Google sheet that I already sent you.
[1285.6s] **Sma Chu**: Yeah.
[1286.1s] **Sma Chu**: Okay.
[1286.7s] **Andrew Foong**: And then I'm going to share with you.
[1290.5s] **Andrew Foong**: It looks something like this.
[1304.6s] **Andrew Foong**: So in a new tab, there's one called End example.
[1307.8s] **Andrew Foong**: And then you see this units for inbound.
[1311.0s] **Andrew Foong**: And then there's revenue units and it's broken down by region, by product.
[1317.0s] **Andrew Foong**: And then there's the month associated with it.
[1322.2s] **Shaan Ahuja**: And it's on this, this table eight.
[1324.2s] **Shaan Ahuja**: Sleep inbound.
[1326.4s] **Sma Chu**: Yeah.
[1327.3s] **Andrew Foong**: Let me check your screen.
[1330.4s] **Andrew Foong**: Yeah, yeah, yeah.
[1331.1s] **Andrew Foong**: If you scroll to the left, there's tabs.
[1338.4s] **Sma Chu**: Maybe not.
[1339.0s] **Andrew Foong**: Maybe go to the right.
[1343.9s] **Shaan Ahuja**: No, I think I'm on a different sheet.
[1346.0s] **Andrew Foong**: Where did I put this?
[1347.8s] **Andrew Foong**: Hold on.
[1349.8s] **Andrew Foong**: No, this isn't.
[1350.7s] **Andrew Foong**: Oh, it still says it's saving.
[1351.9s] **Andrew Foong**: My Internet's doing some jank shit.
[1354.0s] **Sma Chu**: One second.
[1354.9s] **Andrew Foong**: I'm definitely on the.
[1355.8s] **Andrew Foong**: I can see you in.
[1357.5s] **Sma Chu**: Yeah, yeah.
[1359.0s] **Sma Chu**: Okay.
[1360.8s] **Shaan Ahuja**: Are you in SF Sloth?
[1362.9s] **Andrew Foong**: No, I'm in Brazil.
[1364.8s] **Sma Chu**: Oh, wow.
[1366.0s] **Andrew Foong**: I used to live in SF and I visited Andrew last week.
[1371.5s] **Andrew Foong**: So.
[1372.1s] **Sma Chu**: Yeah.
[1376.1s] **Andrew Foong**: Okay.
[1376.4s] **Andrew Foong**: Can you check again?
[1378.6s] **Andrew Foong**: This is good on my end.
[1392.8s] **Andrew Foong**: Yeah, There we go.
[1393.7s] **Sma Chu**: All right.
[1394.2s] **Andrew Foong**: End example.
[1395.0s] **Andrew Foong**: So it looks kind of like this, like a region code.
[1399.7s] **Andrew Foong**: You have this product component.
[1400.9s] **Andrew Foong**: So this is sort of what I was getting at.
[1402.1s] **Andrew Foong**: And that like, ultimately I summarize to this sort of level now the underlying data sets that I have and this is what I want to add to this is.
[1412.3s] **Shaan Ahuja**: They'Re far more granular.
[1415.5s] **Andrew Foong**: It's much more granular.
[1416.3s] **Sma Chu**: Yeah.
[1416.9s] **Sma Chu**: So.
[1422.8s] **Andrew Foong**: Like, no, none of them actually care that much about.
[1429.6s] **Andrew Foong**: So this is where I actually.
[1430.6s] **Andrew Foong**: I do end up with sku, but do show SKU level.
[1436.1s] **Shaan Ahuja**: I need to switch over to see their screen.
[1452.2s] **Shaan Ahuja**: Oh, are you sharing?
[1455.0s] **Andrew Foong**: Oh, no, I wasn't.
[1456.2s] **Andrew Foong**: Sorry, I just thought you were in the.
[1457.7s] **Shaan Ahuja**: Oh, it's on the right here.
[1458.8s] **Shaan Ahuja**: Okay.
[1459.2s] **Sma Chu**: Okay.
[1459.5s] **Shaan Ahuja**: I didn't.
[1460.0s] **Andrew Foong**: Yeah, no, you're good, you're good.
[1462.5s] **Sma Chu**: Okay.
[1471.7s] **Shaan Ahuja**: Okay, I'm starting to piece all the pictures.
[1474.2s] **Sma Chu**: Piece it all together.
[1475.1s] **Sma Chu**: Now.
[1476.3s] **Shaan Ahuja**: This is the product.
[1478.0s] **Andrew Foong**: This is.
[1478.9s] **Sma Chu**: Yeah, yeah.
[1479.9s] **Andrew Foong**: So it's like, if you want to, like, be more specific, it looks, you know, I don't know, some bullshit like this.
[1485.8s] **Sma Chu**: Yeah.
[1490.5s] **Shaan Ahuja**: Revenue.
[1491.1s] **Shaan Ahuja**: Total discount versions of this.
[1494.0s] **Sma Chu**: Yeah.
[1495.3s] **Andrew Foong**: So it's like.
[1495.9s] **Sma Chu**: I want to know.
[1498.2s] **Sma Chu**: Go ahead.
[1501.0s] **Shaan Ahuja**: I'm just trying to piece together all these different cost components.
[1506.6s] **Shaan Ahuja**: How do you determine the component cost?
[1512.6s] **Andrew Foong**: So I was going to say, so let's have a bundle and the bundle is skew.
[1516.9s] **Andrew Foong**: Like, you know, whatever.
[1520.3s] **Andrew Foong**: Oh, actually this is a great example of where.
[1527.5s] **Andrew Foong**: So let's say I have product name Blanket A, Blanket B, Blanket C. Then you have like Ultra Bundle.
[1537.2s] **Andrew Foong**: So Ultra Bundle would have some bullshit that looks like.
[1541.6s] **Andrew Foong**: And I might just say like that Ultra bundle will have some bullshit that looks like this.
[1553.0s] **Andrew Foong**: And that's where so like an Ultra.
[1554.4s] **Sma Chu**: Bundle.
[1556.8s] **Andrew Foong**: Contains in it blanket based pod.
[1560.5s] **Andrew Foong**: Now I know just from pure, simple logic that like the cost, like the freight shipping cost was a thousand dollars.
[1570.0s] **Andrew Foong**: Or I'll just make it simpler.
[1571.2s] **Andrew Foong**: I'll say $100 shipping cost.
[1574.0s] **Andrew Foong**: Okay.
[1574.5s] **Andrew Foong**: So I have these three pieces in here though.
[1577.1s] **Andrew Foong**: So what do I do?
[1578.5s] **Andrew Foong**: So now, okay, blanket is 10% because it doesn't cost.
[1583.3s] **Andrew Foong**: That's simple.
[1584.3s] **Andrew Foong**: A base is very large.
[1586.1s] **Andrew Foong**: A POD is.
[1592.3s] **Sma Chu**: Per product.
[1595.5s] **Shaan Ahuja**: Yeah, that makes perfect sense.
[1597.0s] **Shaan Ahuja**: It's like you have your different costs at the product level and then you have to allocate those costs across the individual components that make up that bundle.
[1607.2s] **Sma Chu**: Yeah, yeah.
[1610.7s] **Sma Chu**: Okay.
[1611.1s] **Shaan Ahuja**: This is great.
[1611.8s] **Shaan Ahuja**: And remind me, this is the finance view or this is the accounting.
[1616.5s] **Shaan Ahuja**: This is the finance view.
[1618.0s] **Andrew Foong**: So finance and accounting view are basically the same thing, except for the part where the way that I have to do the unbundling is different.
[1624.4s] **Andrew Foong**: So all you really need to know, worst case scenario, I have this array that ties to this, but I might have a finance array and I might have an accounting array.
[1634.4s] **Shaan Ahuja**: That's all understood.
[1637.3s] **Sma Chu**: Okay.
[1637.7s] **Andrew Foong**: So from a data model standpoint, it's not really that different.
[1642.2s] **Sma Chu**: Okay.
[1643.5s] **Andrew Foong**: It's just that I have to.
[1644.9s] **Andrew Foong**: It's just, it's just another thing to maintain is the issue, is my point.
[1648.3s] **Sma Chu**: Yeah, yeah, I totally get it.
[1651.1s] **Shaan Ahuja**: And once we have this codified in our system, it won't be something that, you know.
[1656.4s] **Sma Chu**: Yeah, yeah.
[1656.9s] **Andrew Foong**: I guess it should just be something that like, is easy to update and manage and like, see also where like, you know, there's things that are missing and all that jazz.
[1664.6s] **Andrew Foong**: So.
[1666.5s] **Sma Chu**: Yeah, totally.
[1668.5s] **Shaan Ahuja**: Are you able to share with me the underlying data and feel free to like anonymize it or.
[1674.3s] **Shaan Ahuja**: I don't, I don't really care, but just to see the schema that you use to put it all together, like your final joined data table that you use.
[1684.2s] **Sma Chu**: I'll try data use.
[1688.7s] **Shaan Ahuja**: Or if it's pulling from multiple places, that's fine.
[1692.9s] **Andrew Foong**: Let me confirm with Andrew how that should work.
[1695.4s] **Andrew Foong**: But like, I could also give you, like I could give you queries if that's sort of what you're getting at.
[1703.3s] **Andrew Foong**: We can also do another one of these sessions where I can just literally diagram out for you the ERD that I think is really what you're trying to get at and then give you some examples, portions of that query.
[1713.8s] **Andrew Foong**: Yeah, but like, basically this is what I'm trying to get at.
[1715.8s] **Andrew Foong**: It's like, do you have skus that tie to product types?
[1722.2s] **Andrew Foong**: I don't know.
[1722.6s] **Andrew Foong**: I don't know what the best way to do is.
[1723.7s] **Andrew Foong**: Skew product types.
[1729.8s] **Sma Chu**: Yeah.
[1730.3s] **Andrew Foong**: Which tie to bundles.
[1734.6s] **Andrew Foong**: Yeah, Product bundle, product arrays, and then two allocations.
[1747.5s] **Andrew Foong**: So like for each of these I will end up needing to get this.
[1751.2s] **Andrew Foong**: Then on this end, export shipment.
[1757.5s] **Andrew Foong**: And then that's how I get cost.
[1760.7s] **Andrew Foong**: I guess it's like a down arrow here.
[1763.8s] **Sma Chu**: Yeah.
[1765.8s] **Shaan Ahuja**: So the flex support Flexport shipments are like the main cost input.
[1770.3s] **Shaan Ahuja**: I don't know if we answered this.
[1771.9s] **Shaan Ahuja**: Are you tracking the component costs?
[1775.1s] **Shaan Ahuja**: That go into like the actual manufacturing of goods is that also.
[1779.2s] **Andrew Foong**: We do, but that's, that's not sort and flexport.
[1782.5s] **Andrew Foong**: That is a whole world that I think is totally untapped.
[1786.0s] **Andrew Foong**: And frankly, my recommendation to you is like, if you could figure out a clean way to help with that, I think would be good.
[1792.0s] **Andrew Foong**: My understanding is, is that the bomb, like the bill of materials that I think is what you're describing is all living in spreadsheets right now.
[1799.8s] **Andrew Foong**: For the most part.
[1801.2s] **Sma Chu**: Yeah.
[1803.1s] **Andrew Foong**: For what I'm working on, like I was just trying to get revenue discounts really inbound includes freight.
[1809.7s] **Andrew Foong**: So this is sort of redundant.
[1811.2s] **Andrew Foong**: But like I'm trying to get these three pieces with this and then I'm just working my way through the different parts of a P and L. And so like, I know I'm going to.
[1819.4s] **Andrew Foong**: I'm going to have to deal with BOM at some point and it's just a matter of.
[1824.0s] **Sma Chu**: Matter.
[1824.2s] **Shaan Ahuja**: Voice.
[1825.4s] **Andrew Foong**: Yeah, but I think maybe those are the two things.
[1829.8s] **Andrew Foong**: I've only been around for about a month, but between figuring out some clear consolidated way of managing all these freaking SKUs across supply and demand and then also the BOM piece, which we don't even have an inventory system, I think is what I've been told.
[1847.9s] **Andrew Foong**: Um, those are clearly gaping holes.
[1852.0s] **Shaan Ahuja**: Yeah, a hundred percent.
[1854.9s] **Shaan Ahuja**: And I, I think with any growing startup that is the challenge of, you know, you're using Excel and sheets for as long as you can until you don't have to.
[1864.3s] **Shaan Ahuja**: And it seems eight sleep has hung on to sheets in Google maybe more than most companies.
[1871.7s] **Andrew Foong**: Tolerant is I think the issue.
[1874.4s] **Shaan Ahuja**: Yeah, they're too resilient and they're okay with discomfort and, you know, manual processes.
[1880.0s] **Sma Chu**: Yeah.
[1880.6s] **Shaan Ahuja**: And I totally get that.
[1882.4s] **Shaan Ahuja**: So this is really exciting.
[1885.2s] **Shaan Ahuja**: I'm excited to look at more of the data that, you know, we get.
[1889.8s] **Shaan Ahuja**: We can go through together.
[1892.3s] **Shaan Ahuja**: I would love to do some sort of ETL diagram session where we.
[1896.4s] **Shaan Ahuja**: Or ERD session where we go through all the components out.
[1901.1s] **Sma Chu**: Yeah.
[1901.5s] **Andrew Foong**: Okay, sounds good.
[1906.1s] **Andrew Foong**: If you, if you already have.
[1909.2s] **Andrew Foong**: If you, if you sort of get the starting point of where I'm like coming from with this, like, I can also help you edit the fig.
[1916.4s] **Andrew Foong**: The fig jam that you're.
[1917.7s] **Andrew Foong**: That you were dealing with.
[1918.6s] **Sma Chu**: So.
[1919.7s] **Sma Chu**: Sure.
[1920.1s] **Shaan Ahuja**: Yeah, I can, I can make a.
[1921.5s] **Andrew Foong**: What you're doing.
[1922.1s] **Andrew Foong**: I feel like I've just done like a million times of like, okay, I don't know what the hell anybody's saying.
[1926.4s] **Andrew Foong**: I'm gonna, I'll pull out big jam.
[1928.3s] **Andrew Foong**: I'm just gonna start diagramming it in front of them and they can yell at me if it doesn't like, look.
[1931.7s] **Andrew Foong**: Okay, exactly.
[1933.7s] **Shaan Ahuja**: Did you say you started, you started a month and a half ago, sma or did you start this project a month and a half ago?
[1939.5s] **Andrew Foong**: No, I started a month ago, period.
[1941.6s] **Sma Chu**: Okay.
[1942.0s] **Sma Chu**: Oh, wow.
[1942.7s] **Andrew Foong**: This is a big.
[1944.0s] **Shaan Ahuja**: It's a big onboarding project.
[1945.5s] **Shaan Ahuja**: I feel like you're gonna see the whole.
[1947.1s] **Shaan Ahuja**: The whole business.
[1948.7s] **Andrew Foong**: Yeah, pretty much.
[1950.8s] **Shaan Ahuja**: Nice.
[1951.4s] **Shaan Ahuja**: The only missing 2p.
[1953.3s] **Shaan Ahuja**: The only two missing components I still have here are the conversion between our internal skus and the three pl and then finally the like our order channel.
[1967.7s] **Sma Chu**: Okay.
[1968.2s] **Andrew Foong**: Those are two I haven't touched yet.
[1970.2s] **Sma Chu**: Yeah.
[1971.2s] **Sma Chu**: Okay, cool.
[1972.6s] **Shaan Ahuja**: So question mark for now.
[1975.5s] **Sma Chu**: Awesome.
[1976.9s] **Sma Chu**: Let me.
[1977.4s] **Shaan Ahuja**: I'm going to make a public version of this and then I can send this out in our slack.
[1981.3s] **Sma Chu**: Perfect.
[1982.3s] **Shaan Ahuja**: Okay, thank you.
[1983.4s] **Andrew Foong**: And then I can help add comments into it.
[1985.6s] **Andrew Foong**: A worst case scenario.
[1986.5s] **Andrew Foong**: But then obviously we can just set up some more time to go through a specific thing.
[1992.9s] **Sma Chu**: All right, cool.
[1993.4s] **Andrew Foong**: Beautiful.
[1994.2s] **Sma Chu**: All right, thank you, man.
[1995.9s] **Sma Chu**: Bye.
