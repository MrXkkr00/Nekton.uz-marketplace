"""English names and descriptions for the catalog loaded from the bot's Excel files.

The Excel files have only Uzbek and Russian, so English is filled from here: once on the first catalog
seed and once by a data migration for catalogs that already exist. Only empty English fields are
filled, so anything the admin writes is never overwritten. New products get English in the admin.
"""

# Category Uzbek name (as in the Excel file) -> English name.
CATEGORIES_EN: dict[str, str] = {
    "Kasha": "Soft food",
    "Stress": "Stress",
    "Tullov uchun": "Moulting",
    "Kunlik multivitamin": "Daily multivitamin",
    "D3 yetishmovchiligi": "Vitamin D3 deficiency",
    "Kalsiy yetishmovchiligi (difitsit kalsiy)": "Calcium deficiency",
    "Animiya. Qushni faollashtirish": "Anaemia. Bird activation",
    "Qush urugida muammo bor": "Fertility problems",
    "Qush tuxumini yumshab ketishi": "Soft-shelled eggs",
    "Qush imunitetini ko'tarish": "Immune support",
    "Ovqat xazm qilishini yaxshilash": "Better digestion",
    "Ko'payish davrida qo'shimcha quvvat kuch": "Extra energy for breeding",
    "Qush tuxumini kichiklashib ketishi": "Small eggs",
    "Issiqda suvsizlanish": "Dehydration in hot weather",
    "Antibiotik ishlatilganda": "During antibiotic treatment",
    "Jigar ximoyasi": "Liver protection",
    "Qizil rang": "Red colour",
    "Qushlarda qattiq jismoniy zo'riqish": "Heavy physical strain",
    "Kasalliklardan keyin beriladigan vitaminlar": "Vitamins after illness",
    "Gipovitaminoz A": "Vitamin A deficiency",
    "Gipovitaminoz D": "Vitamin D deficiency",
    "Gipovitaminoz E": "Vitamin E deficiency",
    "Gipovitaminoz B": "Vitamin B deficiency",
    "Gipovitaminoz C": "Vitamin C deficiency",
    "Gipovitaminoz K": "Vitamin K deficiency",
    "Sayratish uchun": "For singing",
    "Qushlarni ko'payishga tezlatish": "Faster breeding",
    "Yosh qushlarni ko'payish davriga tayyorlash": "Preparing young birds for breeding",
    "Yosh qushlar uchun super set": "Super set for young birds",
    "Super set DAILY kunlik": "Super set DAILY",
    "Raxid kasalligi": "Rickets",
    "Aktiv qushlar uchun": "For active birds",
}

_CALCIUM = (
    "NEKTON-Calcium-Plus contains organic calcium and magnesium with B vitamins. Organic calcium and "
    "magnesium are absorbed particularly well and quickly, which makes them ideal for breeding and for "
    "calcium deficiency. Calcium works best together with magnesium because of their delicate interaction, "
    "and the added B vitamins support the nerves. This helps breeding go smoothly and makes up for missing "
    "nutrients."
)

# Product import key -> English description (product names are brand names and stay as they are).
PRODUCTS_EN: dict[str, str] = {
    "algae-duo": (
        "NEKTON-Algae-Duo is a feed supplement made of spirulina and chlorella. Spirulina can have a "
        "balancing effect on the immune system and support the bird's defences. Thanks to its valuable "
        "nutrients and vital substances it can also strengthen weakened animals. Chlorella can support the "
        "liver and help detoxify the body. NEKTON-Algae-Duo combines the many benefits of spirulina and "
        "chlorella and, with its natural content of important nutrients and vital substances, is a "
        "high-quality complementary feed that supplies the bird with what it needs most."
    ),
    "b-komplex": (
        "NEKTON-B-Komplex corrects deficiencies, has a positive effect on nerve tissue and optimises the "
        "regulation of protein, fat and carbohydrate metabolism. A lack of B vitamins shows in many health "
        "problems, such as nervous disorders (head twisting), increased irritability, uncoordinated movement "
        "or cramps. Abnormal skin changes and growth disorders can also point to a vitamin B deficiency. Birds "
        "need more B vitamins when they are stressed or ill, and when they are treated with antibiotics or "
        "sulphonamides. NEKTON-B-Komplex dissolves in cold water and is easy to give in drinking water or "
        "soft food. Ideal in combination with NEKTON-S."
    ),
    "babybird": (
        "With carefully selected plant ingredients, NEKTON-Baby-Bird follows the natural diet of birds. "
        "The vegetable oils it contains supply all the vital omega-3, omega-6 and omega-9 fatty acids needed "
        "for cell metabolism. High-quality natural products such as rose hips also contain many "
        "phytonutrients (for example lycopene and galactolipids) that support healthy development of the "
        "circulation, joints and organs. Many herbal ingredients (for example pectins and ascorbic acid) "
        "strengthen the immune system of young birds. This makes young birds more resistant to disease and "
        "helps prevent losses during breeding. NEKTON-Baby-Bird contains probiotic bacteria that support a "
        "healthy crop and gut flora in chicks; the positive effects of Bacillus subtilis have been shown in "
        "many scientific studies. Its prebiotic ingredients also improve the gut flora, so nutrients are "
        "digested well. Besides fructans, NEKTON-Baby-Bird contains a blend of mannan oligosaccharides and "
        "beta-glucans, which are proven to promote beneficial gut bacteria and relieve the immune system by "
        "binding harmful substances."
    ),
    "biotic": (
        "NEKTON-Biotic-Bird is a probiotic supplement for all kinds of birds. Its probiotic bacteria support "
        "enzymatic digestion in the crop and gut, and its prebiotic ingredients promote a natural, healthy "
        "crop and gut flora. Important minerals (electrolytes) support the bird after digestive illness with "
        "diarrhoea. NEKTON-Biotic-Bird helps with digestive disorders, speeds up recovery after illness and "
        "helps rebuild a healthy gut flora after antibiotic treatment. It also has an additional "
        "detoxifying effect. NEKTON-Biotic-Bird can be given before stressful situations (such as transport "
        "and shows) to reduce the strain on the bird, because stress can upset the gut flora and often "
        "causes digestive problems. During breeding it can help digestion and improve the absorption of "
        "nutrients. It contains a blend of mannan oligosaccharides and beta-glucans, proven to promote "
        "beneficial gut bacteria and relieve the immune system by binding harmful substances naturally. "
        "NEKTON-Biotic-Bird combines easily with other NEKTON products."
    ),
    "biotin": (
        "NEKTON-Biotin supports a smooth moult and the regrowth of feathers. It contains all the necessary "
        "vitamins, amino acids, minerals and trace elements, plus 200,000 mcg of biotin per kg, and gives "
        "birds smooth, glossy plumage. Most feather damage seen in kept birds comes down to poor nutrition. "
        "Because feathers are made of a protein-rich substance, a rich and balanced protein diet is essential "
        "for perfect plumage, and the daily diet must contain enough vitamins, minerals and trace elements "
        "for the metabolism to work. Most losses during the moult are caused by too little or unbalanced "
        "protein and/or a poor supply of vitamins and minerals. The unfavourable amino acid ratio of most "
        "plant feeds has been specifically balanced in the NEKTON-Biotin formula. Do not give any other "
        "multivitamin while using NEKTON-Biotin. It dissolves in cold water and is easy to give in drinking "
        "water or soft food."
    ),
    "booster": (
        "NEKTON-Booster is made for birds that need energy that is available quickly during training and "
        "competitions. Its balanced combination of active ingredients lets your birds perform at their best; "
        "it is especially suited to racing pigeons and falcons. NEKTON-Booster contains branched-chain amino "
        "acids for top energy production in flight, and soy protein isolate, which the body can use within "
        "minutes thanks to its short-chain structure, supporting muscle building and recovery. It is a very "
        "good source of energy, increases stamina, strength and activity, and counters fatigue. Thanks to its "
        "balanced composition, NEKTON-Booster is also ideal for building muscle in young birds during "
        "breeding. It dissolves easily in water, and its active ingredients become available to the bird "
        "right after intake."
    ),
    "breedstar": (
        "NEKTON-Breed-Star is a feed supplement developed specifically to support breeding. It contains all "
        "the necessary vitamins, amino acids, minerals and trace elements. It is also high in vitamin E and "
        "contains essential amino acids in a special ratio, which makes it ideal before and during breeding. "
        "NEKTON-Breed-Star makes up for the low vitamin E content of feed and covers the animals' need for "
        "these important nutrients. Birds need more amino acids during breeding; NEKTON-Breed-Star contains "
        "18 amino acids with an especially high share of arginine, lysine, methionine, threonine and "
        "tryptophan. Its vitamin content is adapted to the special needs of birds during breeding and can "
        "prevent health problems caused by a lack of these vital substances. It supports the bird's "
        "metabolism and improves the use of all nutrients taken in with food, strengthening the bird's "
        "defences and performance."
    ),
    "calcium": _CALCIUM,
    "calcium plus": _CALCIUM,
    "e": (
        "NEKTON-E is a complementary feed with alpha-tocopherol, the biologically effective and stable form "
        "of vitamin E. It helps protect cell membranes, neutralise metabolic by-products, and supports "
        "hormone production and muscle function. Above all, NEKTON-E improves fertility, embryo survival and "
        "the vitality of the young. It also stimulates cell metabolism and antibody production, strengthens "
        "the defences and has a positive effect on immunity. NEKTON-E makes up for the low vitamin E content "
        "of feed and covers the animals' need for this important nutrient. It dissolves in water and is "
        "given daily in drinking water or mixed with soft food. Ideal in combination with NEKTON-S and "
        "NEKTON-MSA."
    ),
    "electrolyte": (
        "NEKTON-Electrolyte is a feed supplement that helps birds keep a good fluid and electrolyte balance "
        "after heavy physical effort. Its important electrolytes quickly restore fluid levels and help birds "
        "recover faster from dehydration, hard exertion and strong heat. It can also be used for support "
        "after digestive upsets with diarrhoea."
    ),
    "fly": (
        "NEKTON-Fly contains 13 vitamins, 6 trace elements, 2 amino acids, plus calcium and minerals. It is "
        "made for the needs of active birds, building up enough strength and energy for flying and laying. "
        "NEKTON-Fly contributes greatly to growth, performance, fertility and laying, and has a positive "
        "effect on metabolism. It supports the body during treatment with antibiotics and sulphonamides, "
        "when the need for vitamins and minerals rises. NEKTON-Fly is easy to give in drinking water or mixed "
        "with soft food. Ideal in combination with the mineral supplement NEKTON-MSA. Do not give any other "
        "vitamin product while using NEKTON-Fly."
    ),
    "msa": (
        "NEKTON-MSA is a high-quality mineral mix enriched with vitamin D3, major and trace elements and "
        "amino acids. It supports metabolism and bones, prevents rickets, activates mineral conversion and "
        "helps make up for damage caused by calcium deficiency. NEKTON-MSA covers the higher need for "
        "minerals during breeding and rearing, protects against malabsorption, strengthens defences against "
        "infection and prevents brittle eggs. It supports good bone development in young birds, which is "
        "especially important for preventing later illness caused by vitamin and mineral deficiency. "
        "NEKTON-MSA does not dissolve in water and can easily be mixed with soft food or bird feed."
    ),
    "pollen-power": (
        "Bee pollen is one of nature's highest-quality products, and mixed pollen is very varied in "
        "composition. It naturally contains short-chain proteins, up to 20 amino acids, polyunsaturated "
        "fatty acids, minerals and trace elements such as iron, copper, manganese, zinc and silicic acid, as "
        "well as phosphorus, potassium, magnesium, sulphur and calcium. It also contains vitamin C, vitamins "
        "B1, B2, B6 and B12, biotin, vitamins A, D and E, folic acid, niacin, pantothenic acid, antioxidant "
        "polyphenols such as flavonoids, natural sugars, enzymes, plant hormones and many other useful "
        "substances. Bee pollen has antiviral and antibacterial properties, supports the immune system, has "
        "a good effect on blood values and promotes vitality and well-being. Its varied composition can act "
        "as an energy booster, and its enzymes help the bird absorb nutrients from food better. Much more "
        "than other herbs, oregano acts as a natural antibiotic and strengthens the immune system. It can "
        "also benefit the digestive system, stimulate appetite and the secretion of bile and enzymes, and "
        "support the natural gut flora."
    ),
    "pre-vital+": (
        "NEKTON-PRE-VITAL+ is a combination of pure brewer's yeast (100% Saccharomyces cerevisiae, inactive) "
        "and yeast cell walls. It combines the prebiotic and immune-stimulating effect of yeast cell walls "
        "with the valuable nutrients of brewer's yeast. The gut-stabilising effect of the cell walls helps "
        "the nutrients of the yeast to be absorbed quickly and well, making NEKTON-PRE-VITAL+ a valuable "
        "supplement that can strengthen the immune system and improve the bird's vitality and performance. "
        "The yeast cell wall consists of mannan oligosaccharides (MOS) and beta-glucans, which can reduce "
        "harmful bacteria in the gut and increase beneficial ones, naturally supporting a balanced gut flora. "
        "Brewer's yeast is a high-quality source of protein and supplies many nutrients and active "
        "substances, including B vitamins, about 16 amino acids, minerals and trace elements. "
        "NEKTON-PRE-VITAL+ is a purely natural product without synthetic additives."
    ),
    "q": (
        "NEKTON-Q supports the bird's body in coping with the after-effects of medical treatment, especially "
        "injected antibiotics and sulphonamides, and above all bleeding in organs and tissues. It helps "
        "protect against infection by increasing antibody production, has a positive effect on epithelial "
        "tissue, stabilises circulation and improves blood clotting (especially important during antibiotic "
        "treatment). As the \"epithelial protection vitamin\", vitamin A improves the function and infection "
        "resistance of cell structures. Vitamin E protects cell membranes and supports energy metabolism and "
        "a healthy immune system, and vitamin K keeps blood clotting working. Other vitamins, trace elements "
        "and amino acids important for metabolism are included in balanced proportions. Use NEKTON-Q only "
        "when the bird is ill, and do not give any other vitamin product at the same time. It dissolves in "
        "water and is given daily in drinking water or mixed with soft food."
    ),
    "r": (
        "NEKTON-R is a supplement developed specifically to intensify the colour of red areas of plumage. It "
        "prevents feather colours from fading and can naturally support the bird's health during the moult. "
        "NEKTON-R contains pure brewer's yeast cell walls and combines their prebiotic and "
        "immune-stimulating effect with the valuable nutrients of brewer's yeast, a high-quality source of "
        "protein and many active substances. These nutrients are important building blocks for new feathers, "
        "which the bird needs more of during the moult. Brewer's yeast can also strengthen the immune system "
        "and support the gut flora. Give NEKTON-R in drinking water or soft food from the start of the moult "
        "or rearing until the end of the moult, or until the bird's colour is fully restored."
    ),
    "s": (
        "NEKTON-S contains all the necessary vitamins and is enriched with amino acids, minerals and trace "
        "elements. A vitamin deficiency (hypovitaminosis) is hard to notice in a bird, but if it lasts long "
        "it leads to serious health damage and even early loss of the animal; about 90% of all bird diseases "
        "are caused by poor feeding. NEKTON-S supports the bird's metabolism and greatly improves the use of "
        "all nutrients taken in. It has been used with great success in zoos, animal parks, by breeders and "
        "private keepers around the world for more than 35 years. NEKTON-S is given daily in drinking water "
        "and birds like it very much. Ideal in combination with NEKTON-MSA (minerals) and NEKTON-E (for "
        "breeding)."
    ),
}


def fill_english(category_model, product_model) -> int:
    """Fill empty English fields of seeded categories and products. Returns how many rows changed."""
    changed = 0
    for cat in category_model.objects.filter(name_en=""):
        name = CATEGORIES_EN.get(cat.name_uz.strip())
        if name:
            cat.name_en = name
            cat.save(update_fields=["name_en"])
            changed += 1
    for p in product_model.objects.all():
        fields = []
        if not p.name_en:
            p.name_en = p.name_uz
            fields.append("name_en")
        if not p.description_en and p.import_key:
            desc = PRODUCTS_EN.get(p.import_key)
            if desc:
                p.description_en = desc
                fields.append("description_en")
        if fields:
            p.save(update_fields=fields)
            changed += 1
    return changed
