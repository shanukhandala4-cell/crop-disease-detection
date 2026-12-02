"""Symptoms + step-by-step actions for every disease (English + Hindi). '|' separates the points."""
G = {}
def add(cls, s_en, s_hi, t_en, t_hi):
    G[cls] = (s_en.split("|"), s_hi.split("|"), t_en.split("|"), t_hi.split("|"))

add("Apple___Apple_scab",
    "Olive-green to brown velvety spots on leaves|Dark, rough, scabby and cracked spots on the fruit|Leaves turn yellow and fall early",
    "पत्तों पर जैतूनी-हरे से भूरे मखमली धब्बे|फलों पर काले, खुरदरे, पपड़ीदार और फटे हुए धब्बे|पत्ते पीले होकर समय से पहले गिर जाते हैं",
    "Rake up all fallen leaves and burn or bury them|Prune the tree so sunlight and air reach the inside of the canopy|Water at the base and keep the leaves dry|From bud break, spray the protectant fungicide shown under Shop medicine",
    "गिरे हुए सारे पत्ते इकट्ठा करके जला दें या मिट्टी में दबा दें|पेड़ की छंटाई करें ताकि धूप और हवा अंदर तक पहुँचे|पानी जड़ के पास दें और पत्तों को सूखा रखें|कली फूटने से दुकान की दवा वाला बचाव का फफूंदनाशक छिड़कें")
add("Apple___Black_rot",
    "Brown leaf spots with a purple edge, like a frog's eye|Fruit rots in rings, turns black and shrivels|Cracked, sunken patches on branches",
    "पत्तों पर बैंगनी किनारे वाले भूरे धब्बे, मेंढक की आँख जैसे|फल गोल घेरों में सड़कर काला हो जाता है और सिकुड़ जाता है|टहनियों पर फटे और धँसे हुए हिस्से",
    "Cut out dead or cankered branches and burn them|Pick and destroy all rotten and shrivelled fruit|Clean pruning tools with spirit or bleach between cuts|Spray the fungicide shown under Shop medicine during the growing season",
    "सूखी या घाव वाली टहनियाँ काटकर जला दें|सभी सड़े और सिकुड़े फल तोड़कर नष्ट करें|हर कटाई के बीच औज़ार स्प्रिट या ब्लीच से साफ़ करें|बढ़वार के मौसम में दुकान की दवा वाला फफूंदनाशक छिड़कें")
add("Apple___Cedar_apple_rust",
    "Bright yellow-orange spots on the upper side of leaves|Small tube-like growths under the spots|Leaves and fruit drop early",
    "पत्तों की ऊपरी सतह पर चमकीले पीले-नारंगी धब्बे|धब्बों के नीचे छोटी नली जैसी उभरी रचनाएँ|पत्ते और फल समय से पहले गिर जाते हैं",
    "If possible, remove nearby juniper or cedar trees; the disease needs them to spread|Pick off and destroy infected leaves|Keep the canopy open with regular pruning|Spray the fungicide shown under Shop medicine from the pink bud stage",
    "हो सके तो आसपास के जूनिपर या देवदार के पेड़ हटा दें, रोग फैलने के लिए इन्हें चाहिए|संक्रमित पत्ते तोड़कर नष्ट करें|नियमित छंटाई से पेड़ को खुला रखें|गुलाबी कली अवस्था से दुकान की दवा वाला फफूंदनाशक छिड़कें")
add("Cherry_(including_sour)___Powdery_mildew",
    "White powdery coating on leaves and young shoots|Leaves curl, twist and look distorted|Young shoots grow poorly",
    "पत्तों और नई टहनियों पर सफेद पाउडर जैसी परत|पत्ते मुड़े हुए और टेढ़े-मेढ़े दिखते हैं|नई टहनियाँ ठीक से नहीं बढ़तीं",
    "Prune crowded shoots so air can move through the tree|Mix 1 part milk with 9 parts water and spray on the leaves once a week|Avoid too much nitrogen fertilizer and overhead watering|For a heavy attack use the medicine under Shop medicine; do not spray sulfur above 32 °C",
    "घनी टहनियाँ छाँटें ताकि पेड़ के अंदर हवा चले|1 हिस्सा दूध और 9 हिस्से पानी मिलाकर हफ्ते में एक बार पत्तों पर छिड़कें|ज़्यादा नाइट्रोजन खाद और ऊपर से पानी देने से बचें|ज़्यादा प्रकोप में दुकान की दवा वाली दवा लें; 32 °C से ऊपर तापमान में सल्फर न छिड़कें")
add("Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Long, narrow, rectangular tan or grey spots between the leaf veins|Spots join together and leaves dry out|Starts on the lower leaves",
    "पत्ती की नसों के बीच लंबे, पतले, आयताकार भूरे-स्लेटी धब्बे|धब्बे आपस में जुड़कर पत्ते सुखा देते हैं|शुरुआत नीचे के पत्तों से होती है",
    "Do not grow maize in the same field year after year; rotate with a non-host crop|Plough in or remove old crop residue after harvest|Keep plant spacing so air can move between rows|If the spots spread to the upper leaves, spray the fungicide under Shop medicine",
    "एक ही खेत में हर साल मक्का न लगाएं; दूसरी फसल के साथ फसल चक्र अपनाएं|कटाई के बाद पुराने अवशेष खेत में दबा दें या हटा दें|पौधों के बीच दूरी रखें ताकि कतारों में हवा चले|धब्बे ऊपर के पत्तों तक फैलें तो दुकान की दवा वाला फफूंदनाशक छिड़कें")
add("Corn_(maize)___Common_rust_",
    "Small reddish-brown powdery bumps on both sides of the leaf|Bumps turn black later in the season|Badly hit leaves turn yellow and dry",
    "पत्ते के दोनों तरफ छोटे लाल-भूरे पाउडर जैसे उभार|मौसम के आख़िर में उभार काले पड़ जाते हैं|ज़्यादा प्रभावित पत्ते पीले होकर सूख जाते हैं",
    "Remove and destroy heavily infected plants|Avoid late sowing; late crops get more rust|Next season, choose rust-tolerant hybrids|At the first signs, spray the fungicide under Shop medicine",
    "ज़्यादा संक्रमित पौधे उखाड़कर नष्ट करें|देर से बुवाई न करें, देर की फसल में रस्ट ज़्यादा लगता है|अगले मौसम में रस्ट सहनशील किस्में चुनें|पहले लक्षण दिखते ही दुकान की दवा वाला फफूंदनाशक छिड़कें")
add("Corn_(maize)___Northern_Leaf_Blight",
    "Long cigar-shaped grey-green or tan spots, 3 to 15 cm long|Starts on the lower leaves and moves up|Large parts of the leaf dry out in wet weather",
    "लंबे सिगार जैसे हरे-स्लेटी या भूरे धब्बे, 3 से 15 सेमी लंबे|शुरुआत नीचे के पत्तों से होकर ऊपर बढ़ती है|गीले मौसम में पत्ते का बड़ा हिस्सा सूख जाता है",
    "Rotate crops and plough in the old residue|Choose resistant hybrids next season|Avoid very dense sowing|Spray the fungicide under Shop medicine if spots appear before flowering",
    "फसल चक्र अपनाएं और पुराने अवशेष खेत में दबाएं|अगले मौसम में प्रतिरोधी किस्में चुनें|बहुत घनी बुवाई न करें|फूल आने से पहले धब्बे दिखें तो दुकान की दवा वाला फफूंदनाशक छिड़कें")
add("Grape___Black_rot",
    "Small brown round spots with a dark edge on leaves|Berries turn brown, shrivel and become hard black mummies|Tiny black dots inside the spots",
    "पत्तों पर गहरे किनारे वाले छोटे गोल भूरे धब्बे|अंगूर भूरे होकर सिकुड़ते हैं और सख़्त काली ममी जैसे बन जाते हैं|धब्बों के अंदर छोटे काले बिंदु",
    "Pick off and destroy all shrivelled berries and infected leaves|Prune and tie the vines so the canopy stays open|Keep weeds and fallen debris cleared under the vines|Start spraying the fungicide under Shop medicine early, when new shoots begin to grow",
    "सिकुड़े अंगूर और संक्रमित पत्ते तोड़कर नष्ट करें|बेलों की छंटाई और बाँधाई करें ताकि वे खुली रहें|बेलों के नीचे खरपतवार और गिरा कचरा साफ़ रखें|नए कल्ले बढ़ने की शुरुआत से ही दुकान की दवा वाला फफूंदनाशक छिड़कना शुरू करें")
add("Grape___Esca_(Black_Measles)",
    "Yellow or red stripes between leaf veins with dry edges (tiger stripes)|Small dark spots on the berries|Branches or the whole vine can wilt suddenly",
    "पत्ती की नसों के बीच सूखे किनारों वाली पीली या लाल धारियाँ (बाघ की धारियों जैसी)|अंगूरों पर छोटे काले धब्बे|टहनियाँ या पूरी बेल अचानक मुरझा सकती है",
    "There is no cure, so act early to slow the spread|Cut out infected wood in dry weather, well below the damage, and burn it|Cover large pruning cuts with a wound sealant|Never prune in wet weather and clean tools after every vine; ask your horticulture officer for advice",
    "इसका कोई इलाज नहीं है, इसलिए फैलाव धीमा करने के लिए जल्दी कदम उठाएं|सूखे मौसम में संक्रमित लकड़ी को नुकसान वाले हिस्से से काफ़ी नीचे काटें और जला दें|बड़े कटे हिस्सों पर घाव की दवा (सीलेंट) लगाएं|गीले मौसम में छंटाई कभी न करें, हर बेल के बाद औज़ार साफ़ करें; उद्यान अधिकारी से सलाह लें")
add("Grape___Leaf_blight_(Isariopsis_Leaf_Spot)",
    "Dark brown angular spots on the leaves|Grey fuzzy growth under the spots|Leaves dry up and fall",
    "पत्तों पर गहरे भूरे कोणीय धब्बे|धब्बों के नीचे स्लेटी रोएँदार परत|पत्ते सूखकर गिर जाते हैं",
    "Remove infected leaves and destroy them|Thin out the canopy so air reaches every leaf|Avoid sprinkler or overhead watering|Spray the fungicide under Shop medicine and repeat if the weather stays wet",
    "संक्रमित पत्ते हटाकर नष्ट करें|बेल का घनापन कम करें ताकि हर पत्ते तक हवा पहुँचे|फव्वारे या ऊपर से पानी न दें|दुकान की दवा वाला फफूंदनाशक छिड़कें और मौसम गीला रहे तो दोहराएं")
add("Orange___Haunglongbing_(Citrus_greening)",
    "Yellow shoots and blotchy, mottled leaves (yellowing is not the same on both sides of the midrib)|Small, lopsided fruit that stay green at the bottom and taste bitter|Twigs dry from the tip and the tree slowly declines",
    "पीली टहनियाँ और धब्बेदार पत्ते (बीच की नस के दोनों तरफ़ पीलापन बराबर नहीं)|छोटे, टेढ़े फल जो नीचे से हरे रहते हैं और कड़वे होते हैं|टहनियाँ सिरे से सूखती हैं और पेड़ धीरे-धीरे कमज़ोर होता है",
    "There is no cure for this disease|Remove and destroy infected trees so it does not spread to healthy ones|Control the psyllid insect that carries the disease (see Shop medicine)|Plant only disease-free nursery plants and tell your horticulture department about the outbreak",
    "इस रोग का कोई इलाज नहीं है|संक्रमित पेड़ हटाकर नष्ट करें ताकि रोग स्वस्थ पेड़ों में न फैले|रोग फैलाने वाले सिल्लिड कीट को नियंत्रित करें (दुकान की दवा देखें)|सिर्फ़ रोगमुक्त नर्सरी के पौधे लगाएं और उद्यान विभाग को इसकी सूचना दें")
add("Peach___Bacterial_spot",
    "Small purple-brown angular spots on leaves; spots can fall out and leave holes|Pitted, cracked spots on the fruit|Leaves turn yellow and drop early",
    "पत्तों पर छोटे बैंगनी-भूरे कोणीय धब्बे; धब्बे गिरकर छेद छोड़ सकते हैं|फलों पर गड्ढेदार, फटे हुए धब्बे|पत्ते पीले होकर समय से पहले गिर जाते हैं",
    "Do not water from above; water at the base|Prune so the tree dries quickly after rain|Remove and destroy badly infected twigs and leaves|Spray the copper-based medicine under Shop medicine early in the season",
    "ऊपर से पानी न दें; जड़ के पास पानी दें|छंटाई करें ताकि बारिश के बाद पेड़ जल्दी सूखे|ज़्यादा संक्रमित टहनियाँ और पत्ते हटाकर नष्ट करें|मौसम की शुरुआत में दुकान की दवा वाली कॉपर वाली दवा छिड़कें")
add("Pepper,_bell___Bacterial_spot",
    "Small water-soaked spots on leaves that turn dark brown with a yellow ring|Rough, raised, scabby spots on the fruit|Heavily spotted leaves drop",
    "पत्तों पर छोटे पानी जैसे धब्बे जो पीले घेरे के साथ गहरे भूरे हो जाते हैं|फलों पर खुरदरे, उभरे हुए पपड़ीदार धब्बे|ज़्यादा धब्बों वाले पत्ते गिर जाते हैं",
    "Remove and destroy infected plants and leaves|Do not work in the field when the plants are wet|Use clean seed and do not grow peppers in the same field for 2 years|Spray the copper-based medicine under Shop medicine",
    "संक्रमित पौधे और पत्ते हटाकर नष्ट करें|पौधे गीले हों तब खेत में काम न करें|साफ़ बीज इस्तेमाल करें और 2 साल तक उसी खेत में शिमला मिर्च न लगाएं|दुकान की दवा वाली कॉपर वाली दवा छिड़कें")
EB_S = ("Dark brown spots with rings inside, like a target, on the older leaves|Yellow patches around the spots; the leaves dry|Dark sunken patches on the tubers or fruit",
        "पुराने पत्तों पर भीतर घेरों वाले गहरे भूरे धब्बे, निशाने जैसे|धब्बों के आसपास पीले हिस्से; पत्ते सूखते हैं|कंदों या फलों पर काले धँसे हुए धब्बे")
EB_T = ("Remove infected lower leaves and destroy them|Mix 1 teaspoon (about 5 g) of baking soda and a few drops of liquid soap in 1 litre of water; spray on the leaves|Water at the base and add mulch so soil does not splash onto the leaves|If it keeps spreading, use the medicine under Shop medicine",
        "नीचे के संक्रमित पत्ते हटाकर नष्ट करें|1 लीटर पानी में 1 चम्मच (लगभग 5 ग्राम) बेकिंग सोडा और कुछ बूँदें तरल साबुन मिलाकर पत्तों पर छिड़कें|पानी जड़ के पास दें और मल्च बिछाएं ताकि मिट्टी के छींटे पत्तों पर न लगें|फिर भी बढ़े तो दुकान की दवा वाली दवा इस्तेमाल करें")
add("Potato___Early_blight", *EB_S, *EB_T)
add("Tomato___Early_blight", *EB_S, *EB_T)
LB_T = ("Act the same day: remove infected plants and destroy them; do not compost|Do not irrigate in the evening; keep the field well drained|Spray the medicine under Shop medicine on the healthy plants around, to protect them|Do not store infected tubers or fruit with healthy ones",
        "उसी दिन कदम उठाएं: संक्रमित पौधे हटाकर नष्ट करें, कंपोस्ट में न डालें|शाम को सिंचाई न करें; खेत में पानी न रुकने दें|आसपास के स्वस्थ पौधों को बचाने के लिए दुकान की दवा वाली दवा छिड़कें|संक्रमित कंद या फल स्वस्थ के साथ भंडार न करें")
add("Potato___Late_blight",
    "Dark, water-soaked patches on leaves that spread very fast|White fuzzy growth under the leaf in humid weather|Brown rot inside the tubers",
    "पत्तों पर गहरे, पानी जैसे धब्बे जो बहुत तेज़ी से फैलते हैं|नमी वाले मौसम में पत्ते के नीचे सफेद रोएँदार परत|कंदों के अंदर भूरी सड़न", *LB_T)
add("Tomato___Late_blight",
    "Dark, greasy-looking blotches on leaves and stems|White fuzzy growth under the leaves in humid weather|Hard, brown, spreading patches on the fruit",
    "पत्तों और तनों पर गहरे, चिकने-से धब्बे|नमी वाले मौसम में पत्तों के नीचे सफेद रोएँदार परत|फलों पर सख़्त, भूरे, फैलते धब्बे", *LB_T)
add("Squash___Powdery_mildew",
    "White powdery patches on the upper side of leaves|Leaves turn yellow, then brown and dry|Fewer and smaller fruit",
    "पत्तों की ऊपरी सतह पर सफेद पाउडर जैसे धब्बे|पत्ते पीले, फिर भूरे होकर सूख जाते हैं|फल कम और छोटे लगते हैं",
    "Remove the most infected leaves|Mix 1 part milk with 9 parts water and spray on the leaves once a week; neem oil also works|Give the plants wide spacing and morning sun|For a heavy attack use the medicine under Shop medicine; do not spray sulfur above 32 °C",
    "सबसे ज़्यादा संक्रमित पत्ते हटा दें|1 हिस्सा दूध और 9 हिस्से पानी मिलाकर हफ्ते में एक बार पत्तों पर छिड़कें; नीम का तेल भी काम करता है|पौधों के बीच ज़्यादा दूरी रखें और सुबह की धूप मिलने दें|ज़्यादा प्रकोप में दुकान की दवा वाली दवा लें; 32 °C से ऊपर सल्फर न छिड़कें")
add("Strawberry___Leaf_scorch",
    "Many small purple spots on the upper side of the leaves|Spot centres turn grey-brown; leaves look scorched|Badly hit leaves dry and curl",
    "पत्तों की ऊपरी सतह पर कई छोटे बैंगनी धब्बे|धब्बों का बीच का हिस्सा स्लेटी-भूरा हो जाता है; पत्ते झुलसे लगते हैं|ज़्यादा प्रभावित पत्ते सूखकर मुड़ जाते हैं",
    "Remove infected and dead leaves and destroy them|Keep plants spaced so air can move; avoid overhead watering|Keep the soil evenly moist, not waterlogged|Spray the medicine under Shop medicine if the spots keep spreading",
    "संक्रमित और सूखे पत्ते हटाकर नष्ट करें|पौधों के बीच दूरी रखें ताकि हवा चले; ऊपर से पानी न दें|मिट्टी में बराबर नमी रखें, पानी जमा न होने दें|धब्बे बढ़ते रहें तो दुकान की दवा वाली दवा छिड़कें")
add("Tomato___Bacterial_spot",
    "Small dark, greasy-looking spots on leaves with a yellow ring|Rough, raised, scabby spots on the fruit|Leaves turn yellow and drop",
    "पत्तों पर पीले घेरे वाले छोटे काले, चिकने-से धब्बे|फलों पर खुरदरे, उभरे पपड़ीदार धब्बे|पत्ते पीले होकर गिर जाते हैं",
    "Remove infected leaves and destroy them|Do not touch or work with the plants when they are wet|Use drip or base watering instead of sprinklers|Spray the copper-based medicine under Shop medicine; rotate crops for 2 years",
    "संक्रमित पत्ते हटाकर नष्ट करें|पौधे गीले हों तब उन्हें छुएं या काम न करें|फव्वारे की जगह ड्रिप या जड़ के पास पानी दें|दुकान की दवा वाली कॉपर वाली दवा छिड़कें; 2 साल तक फसल चक्र अपनाएं")
add("Tomato___Leaf_Mold",
    "Pale green or yellow spots on the upper side of leaves|Olive-brown velvety mold under the spots|Leaves curl, dry and drop; common in humid weather",
    "पत्तों की ऊपरी सतह पर हल्के हरे या पीले धब्बे|धब्बों के नीचे जैतूनी-भूरी मखमली फफूंद|पत्ते मुड़कर सूखते और गिरते हैं; नमी वाले मौसम में आम",
    "Improve ventilation and lower the humidity around the plants|Water at the base in the morning; keep the leaves dry|Remove infected lower leaves and destroy them|Spray the medicine under Shop medicine if the spots keep spreading",
    "हवा का संचार बढ़ाएं और पौधों के आसपास नमी कम करें|सुबह जड़ के पास पानी दें; पत्ते सूखे रखें|नीचे के संक्रमित पत्ते हटाकर नष्ट करें|धब्बे बढ़ते रहें तो दुकान की दवा वाली दवा छिड़कें")
add("Tomato___Septoria_leaf_spot",
    "Many small round spots with a dark edge and a grey-white centre|Tiny black dots in the centre of the spots|Starts on lower leaves; leaves dry and drop",
    "गहरे किनारे और स्लेटी-सफेद बीच वाले कई छोटे गोल धब्बे|धब्बों के बीच में छोटे काले बिंदु|शुरुआत नीचे के पत्तों से; पत्ते सूखकर गिरते हैं",
    "Remove infected lower leaves and destroy them|Mulch the soil so rain does not splash soil onto the leaves|Do not grow tomato or potato in the same field for 2 to 3 years|Spray the medicine under Shop medicine and repeat as per the label",
    "नीचे के संक्रमित पत्ते हटाकर नष्ट करें|मिट्टी पर मल्च बिछाएं ताकि बारिश में मिट्टी के छींटे पत्तों पर न लगें|2 से 3 साल तक उसी खेत में टमाटर या आलू न लगाएं|दुकान की दवा वाली दवा छिड़कें और लेबल के अनुसार दोहराएं")
add("Tomato___Spider_mites Two-spotted_spider_mite",
    "Tiny yellow or white speckles on the leaves|Fine webbing under the leaves|Leaves turn bronze, dry and fall; worse in hot, dry weather",
    "पत्तों पर छोटे पीले या सफेद बिंदु|पत्तों के नीचे बारीक जाला|पत्ते काँसे जैसे रंग के होकर सूखते और गिरते हैं; गर्म, सूखे मौसम में ज़्यादा",
    "Wash the underside of the leaves with a strong jet of water|Spray neem oil (3 to 5 ml per litre of water) or a mild soap solution in the evening|Keep plants well watered and reduce dust; dry, stressed plants get more mites|For a heavy attack ask your agri shop for a suitable miticide (see Shop medicine)",
    "पत्तों के नीचे का हिस्सा तेज़ पानी की धार से धोएं|शाम को नीम का तेल (3 से 5 मिली प्रति लीटर पानी) या हल्का साबुन का घोल छिड़कें|पौधों को ठीक से पानी दें और धूल कम करें; सूखे, कमज़ोर पौधों पर माइट ज़्यादा लगते हैं|ज़्यादा प्रकोप में कृषि दुकान से उपयुक्त माइटनाशक लें (दुकान की दवा देखें)")
add("Tomato___Target_Spot",
    "Brown spots with rings inside, like a target, and a yellow edge|Spots join together and leaves dry|Sunken brown spots on the fruit",
    "भीतर घेरों वाले भूरे धब्बे, निशाने जैसे, पीले किनारे के साथ|धब्बे जुड़कर पत्ते सुखा देते हैं|फलों पर धँसे हुए भूरे धब्बे",
    "Remove infected leaves and destroy them|Do not water from above; stake the plants so leaves stay off the ground|Keep plants spaced so air can move|Spray the medicine under Shop medicine if it spreads",
    "संक्रमित पत्ते हटाकर नष्ट करें|ऊपर से पानी न दें; पौधों को सहारा दें ताकि पत्ते ज़मीन से ऊपर रहें|पौधों के बीच दूरी रखें ताकि हवा चले|फैलता रहे तो दुकान की दवा वाली दवा छिड़कें")
add("Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Leaves curl upward and turn yellow at the edges|Plants stay small and bushy|Flowers drop and very few fruit form",
    "पत्ते ऊपर की ओर मुड़ते हैं और किनारों से पीले होते हैं|पौधे छोटे और झाड़ी जैसे रह जाते हैं|फूल झड़ते हैं और बहुत कम फल लगते हैं",
    "This is a virus and cannot be cured; uproot infected plants and destroy them|The virus is spread by whiteflies: hang yellow sticky traps and spray neem oil|Cover nursery beds with fine insect net|Next season use resistant varieties and healthy seedlings; see Shop medicine for whitefly control",
    "यह विषाणु रोग है और इसका इलाज नहीं है; संक्रमित पौधे उखाड़कर नष्ट करें|रोग सफेद मक्खी से फैलता है: पीले चिपचिपे जाल लगाएं और नीम का तेल छिड़कें|नर्सरी की क्यारियाँ बारीक कीट-जाली से ढकें|अगले मौसम में प्रतिरोधी किस्में और स्वस्थ पौध लगाएं; सफेद मक्खी नियंत्रण के लिए दुकान की दवा देखें")
add("Tomato___Tomato_mosaic_virus",
    "Light and dark green mottled (mosaic) pattern on leaves|Leaves are curled, narrow and distorted|Plants stay small; fruit ripens unevenly",
    "पत्तों पर हल्के और गहरे हरे चितकबरे (मोज़ेक) निशान|पत्ते मुड़े, पतले और बेढंगे हो जाते हैं|पौधे छोटे रहते हैं; फल बराबर नहीं पकते",
    "This is a virus and cannot be cured; uproot infected plants and destroy them|Wash your hands and tools with soap and water before touching healthy plants|Do not handle plants after using tobacco without washing your hands|Next season use virus-free seed and resistant varieties",
    "यह विषाणु रोग है और इसका इलाज नहीं है; संक्रमित पौधे उखाड़कर नष्ट करें|स्वस्थ पौधों को छूने से पहले हाथ और औज़ार साबुन-पानी से धोएं|तंबाकू छूने के बाद बिना हाथ धोए पौधों को न छुएं|अगले मौसम में रोगमुक्त बीज और प्रतिरोधी किस्में लगाएं")

def guide(cls):
    g = G.get(cls)
    if not g:
        return {}
    return {"symptoms": g[0], "symptoms_hi": g[1], "steps": g[2], "steps_hi": g[3]}