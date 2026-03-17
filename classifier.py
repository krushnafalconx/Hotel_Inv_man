"""
classifier.py
Deep keyword classifier built from exhaustive analysis of the actual hotel ERP data.
Every category maps to real items found in the Sky_Jana_Item_Master sheet.
Matching is case-insensitive. Order is important — specific rules first.
"""


import re
from inventory_knowledge import predict_category_from_knowledge, detect_subcategory

CATEGORY_RULES = [

    # ═══════════════════ BEVERAGES — Alcoholic ═══════════════════

    ("Beer", [
        r"\bbeer\b", r"\blager\b", r"\bale\b(?!.*\bgale\b)", r"\bstout\b",
        r"\bbira\b", r"\bkingfisher\b", r"\bhoegaarden\b", r"\bheineken\b",
        r"\bbreezer\b", r"\berdinger\b", r"\bperoni\b", r"\bamste[l]?\b",
        r"\bcarlsberg\b", r"\bcoronab\b", r"\bbudweiser\b",
        r"\bchang\b.*\bml\b", r"\bengker\b", r"\btuborg\b",
        r"\bstella artois\b", r"\bblue moon\b", r"\bkeg\b.*\bbeer\b",
    ]),

    ("Wine", [
        r"\bwine\b", r"\bchampagne\b", r"\bprosecco\b", r"\bcava\b",
        r"\bchardonnay\b", r"\bcabernet\b", r"\bsauvignon\b", r"\bmerlot\b",
        r"\bpinot\b", r"\bshiraz\b", r"\bviogni\b", r"\bzinfandel\b",
        r"\bchianti\b", r"\bbarolo\b", r"\bbrunello\b", r"\bsangiovese\b",
        r"\bdom perignon\b", r"\bmoet\b", r"\bveuve\b", r"\btaittinger\b",
        r"\bsancerre\b", r"\bchablis\b", r"\brioja\b",
        r"\bpetit verdot\b", r"\bvinho verde\b",
        r"\brum & rothschild\b|\brupert\b.*\brothschild\b",
        r"\bdolin\b.*\bvermouth\b",
    ]),

    ("Whisky", [
        r"\bwhisky\b", r"\bwhiskey\b", r"\bscotch\b", r"\bbourbon\b",
        r"\bsingle malt\b", r"\bblended malt\b", r"\bjameson\b",
        r"\bjim beam\b", r"\bjack daniel\b", r"\bchivas\b",
        r"\bballantine\b", r"\bjohnnie walker\b", r"\b100 pipers\b",
        r"\bteacher[s]?\b", r"\bblack dog\b", r"\bamrut\b", r"\bindri\b",
        r"\brampur\b", r"\bpaul john\b", r"\baberfeldy\b", r"\baberlour\b",
        r"\bbowmore\b", r"\bcardhu\b", r"\bcraigellachie\b",
        r"\bglenfiddich\b", r"\bglenlivet\b", r"\bglenmorangie\b",
        r"\blaphroaig\b", r"\bdalmore\b", r"\bmacallan\b", r"\btalisker\b",
        r"\bhibiki\b", r"\bsuntory toki\b", r"\bdevans\b",
    ]),

    ("Rum", [
        r"\brum\b", r"\bbacardi\b", r"\bold monk\b", r"\bcaptain morgan\b",
        r"\bdiplomatico\b", r"\bappleton\b", r"\bhavana\b",
        r"\bbarbancourt\b", r"\bwhite rum\b", r"\bdark rum\b", r"\bspiced rum\b",
    ]),

    ("Vodka", [
        r"\bvodka\b", r"\bvokda\b", r"\babsolut\b", r"\bbeluga\b",
        r"\bciroc\b", r"\bgrey goose\b", r"\bketel one\b", r"\bsmirnoff\b",
        r"\beristoff\b", r"\bsmoke lab\b", r"\bbelvedere\b",
        r"\bstolichnaya\b|\bstoli\b",
    ]),

    ("Gin", [
        r"\bgin\b", r"\bbombay sapphire\b", r"\btanqueray\b",
        r"\bmonkey 47\b", r"\broku\b", r"\bstar of bombay\b",
        r"\bhendrick[s]?\b", r"\bhapusa\b", r"\bjaisalmer\b.*\bgin\b",
        r"\bstranger.*sons\b", r"\bgordon[s]?\b.*\bgin\b",
        r"\bbeefeater\b", r"\bgreater than\b.*\bgin\b",
    ]),

    ("Tequila", [
        r"\btequila\b", r"\btequilla\b", r"\bpatron\b", r"\bcamino real\b",
        r"\bmezcal\b", r"\bel diezamo\b", r"\bviva mojo\b",
    ]),

    ("Cognac & Brandy", [
        r"\bcognac\b", r"\bbrandy\b", r"\bhennessy\b", r"\bremy martin\b",
        r"\bcourvoisier\b", r"\bvsop\b", r"\bv\.s\.o\.p\b",
        r"\bmorpheus\b", r"\bhobson[s]?\b", r"\bmansion house\b",
        r"\bst remy\b", r"\bbeehive\b.*\bvsop\b",
        r"\bsaint louis\b.*\bgrap\b", r"\btorres\b.*\bbrandy\b",
    ]),

    ("Liqueur & Aperitif", [
        r"\bliqueur\b", r"\bliquer\b", r"\baperiti[fv]\b",
        r"\bbitters?\b", r"\bamaro\b", r"\bamaret?to\b", r"\bkahlua\b",
        r"\bcampari\b", r"\bcointreau\b", r"\bgrand marnier\b",
        r"\btriple sec\b", r"\bst\.?\s*germain\b", r"\bfrangelico\b",
        r"\bbailey[s]?\b", r"\bmidori\b", r"\blimoncello\b",
        r"\bgaliano\b", r"\bpimm[s]?\b", r"\bpastis\b",
        r"\banisette\b", r"\babsinthe?\b", r"\bcassis\b",
        r"\bchambord\b", r"\bdrambuie\b", r"\bkummel\b",
        r"\bmaraschino\b", r"\bfernet\b",
        r"\bmartini\b.*\b(bianco|rosso|fiero|dry|extra)\b",
        r"\bcinzano\b", r"\blillet\b", r"\bvermouth\b", r"\bsambuca\b",
        r"\bschnapps\b", r"\bblue curacao\b", r"\bpassoa\b",
        r"\bricard\b", r"\bhapsburg\b", r"\bselect bitter\b",
        r"\bangustra bitter\b", r"\bfragelico\b",
        r"\bcoffee bitters\b", r"\brhubarb bitters\b", r"\bsour cherry bitters\b",
    ]),

    # ═══════════════════ BEVERAGES — Non-Alcoholic ═══════════════════

    ("Soft Drinks", [
        r"\bcoke\b", r"\bpepsi\b", r"\bfanta\b", r"\bsprite\b",
        r"\blimca\b", r"\bthums up\b", r"\bmaaza\b",
        r"\bred bull\b", r"\benergy drink\b", r"\bschweppes\b",
        r"\btonic water\b", r"\bginger ale\b|\bgingeral\b",
        r"\blemonade\b", r"\bsquash\b", r"\bcola\b",
        r"\bsoda\b(?!.*\bbaking\b)", r"\beverages?\b",
        r"\bjuice\b", r"\bnectar\b", r"\bmocktail\b",
        r"\biced tea\b", r"\bbarley water\b",
        r"\bhydration mix\b", r"\bgreen apple.*mix\b",
        r"\bsangria\b.*\bmix\b", r"\bbreezer\b",
    ]),

    ("Water", [
        r"\bmineral water\b", r"\bpackaged water\b",
        r"\bbisleri\b", r"\bperrier\b", r"\bevian\b",
        r"\bsvva\b", r"\bvedika\b", r"\bkinley\b.*\bwater\b",
        r"\baquafina\b", r"\bsmartwater\b", r"\bvoss\b",
        r"\bstill water\b", r"\bsparkling water\b",
        r"^water\s",
    ]),

    ("Tea & Coffee", [
        r"\btea\b", r"\bcoffee\b", r"\bespresso\b", r"\bcappuccino\b",
        r"\blatte\b", r"\bmocha\b", r"\bchamomile\b", r"\bherbal tea\b",
        r"\bgreen tea\b", r"\bdarjeeling\b", r"\boolonga?\b",
        r"\bnescafe\b", r"\blavazza\b", r"\btwinings\b", r"\blipton\b",
    ]),

    # ═══════════════════ TOBACCO ═══════════════════

    ("Tobacco & Cigars", [
        r"\bcigar\b", r"\bcigarette\b", r"\btobacco\b",
        r"\bnicoti[n]\b", r"\bdavidoff\b", r"\bmontecristo\b",
        r"\bcohibas?\b", r"\bpartagas\b", r"\bocky patel\b",
        r"\bvedado\b", r"\bmacanudo\b",
    ]),

    # ═══════════════════ FOOD — Meat ═══════════════════

    ("Chicken", [
        r"\bchicken\b", r"\bbroiler\b", r"\bpoultry\b",
    ]),

    ("Mutton & Lamb", [
        r"\bmutton\b", r"\bgoat\b", r"\blamb\b",
        r"\bkheema\b", r"\bkeema\b",
    ]),

    ("Fish & Seafood", [
        r"\bfish\b", r"\bbasa\b", r"\bsurmai\b", r"\bsalmon\b",
        r"\btuna\b", r"\btilapia\b", r"\bpomfret\b", r"\brohu\b",
        r"\bkatla\b", r"\bhilsa\b", r"\bbhetki\b", r"\bsardine\b",
        r"\banchov\b", r"\bhamachi\b", r"\bmaguro\b", r"\bchutoro\b",
        r"\byellow tail\b", r"\bsea bass\b", r"\bhaddock\b",
        r"\bmackerel\b", r"\bsquid\b", r"\boctopus\b", r"\bcrab\b",
        r"\blobster\b", r"\boyster\b", r"\bclam\b", r"\bmussel\b",
        r"\bscallop\b", r"\bseafood\b", r"\bbekti\b", r"\bkingfish\b",
        r"\bbarramundi\b",
    ]),

    ("Egg", [r"\beggs?\b"]),

    ("Prawn & Shrimp", [r"\bprawns?\b", r"\bshrip?mps?\b"]),

    ("Beef & Buffalo", [
        r"\bbeef\b", r"\bbuffalo\b", r"\bbuffalow\b",
        r"\bveal\b", r"\bwagyu\b", r"\bbrisket\b",
    ]),

    ("Duck & Poultry", [
        r"\bduck\b", r"\bturkey\b", r"\bquail\b",
        r"\bpeking\b.*\bduck\b", r"\bgoose\b",
    ]),

    ("Pork", [
        r"\bpork\b", r"\bbacon\b",
        r"\bham\b(?!\s*burger)",
        r"\bsalami\b", r"\bpepperoni\b",
        r"\bprosciutto\b", r"\bpancetta\b",
    ]),

    # ═══════════════════ FOOD — Dairy ═══════════════════

    ("Dairy", [
        r"\bmilk\b", r"\bcheese\b", r"\bbutter\b", r"\bpaneer\b",
        r"\bghee\b", r"\byogurt\b", r"\bcurd\b",
        r"\bfresh cream\b",
        r"\bheavy cream\b", r"\bwhipping cream\b", r"\bdouble cream\b",
        r"\bwhey\b", r"\blassi\b", r"\bkhoya\b", r"\bmawa\b",
        r"\bice.?cream\b", r"\bgelato\b", r"\bsorbet\b",
        r"\bcreamer\b", r"\bmascarpone\b", r"\bricotta\b",
        r"\bparmesan\b|\bparmigiano\b", r"\bbrie\b", r"\bcamembert\b",
        r"\bedam\b", r"\bfeta\b", r"\bhalloumi\b",
        r"\bcheddar\b|\bchedder\b", r"\bgouda\b", r"\bgruyere\b",
        r"\bemmental\b", r"\bmozzarella\b", r"\bprocessed cheese\b",
        r"\bcream cheese\b", r"\bsour cream\b",
        r"\bcondensed milk\b", r"\bevaporated milk\b",
        r"\boat milk\b", r"\balmond milk\b", r"\bsoy milk\b",
        r"\bcoconut milk\b",
    ]),

    # ═══════════════════ FOOD — Produce ═══════════════════

    ("Vegetables", [
        r"\bvegetable\b", r"\btomato\b", r"\bonion\b", r"\bpotato\b",
        r"\bcabbage\b", r"\bcauliflower\b", r"\bbroccoli\b",
        r"\bcarrot\b", r"\bspinach\b", r"\bpalak\b", r"\bmethi\b",
        r"\bcoriander\b", r"\bcapsicum\b", r"\bbitter gourd\b",
        r"\bbottle gourd\b", r"\bpumpkin\b", r"\bpeas\b",
        r"\bcelery\b", r"\bcucumber\b", r"\bturnip\b",
        r"\bradish\b", r"\bbeetroot\b", r"\bbrinjal\b",
        r"\beggplant\b", r"\bokra\b", r"\blady finger\b",
        r"\bcolocasia\b|\barbi\b", r"\bamboo shoot\b",
        r"\basparagus\b", r"\bartichoke\b", r"\bedamame\b",
        r"\bleek\b", r"\bfennel\b", r"\bzucchini\b|\bcourgette\b",
        r"\bsweet potato\b|\byam\b", r"\bbaby corn\b",
        r"\bbaby carrot\b", r"\bbaby beetroot\b", r"\bbaby beet\b",
        r"\bbaby radish\b", r"\bbaby spinach\b",
        r"\bspring onion\b|\bgreen onion\b|\bscallion\b",
        r"\bceleriac?\b", r"\bkale\b", r"\bbok choy\b|\bpak choi\b",
        r"\bwater chestnut\b", r"\bsnow peas?\b",
        r"\braw banana\b", r"\bgreen banana\b", r"\bbanana leaf\b",
        r"\braw mango\b", r"\bgreen mango\b",
        r"\blettuce\b", r"\biceberg\b", r"\barugula\b|\brocket\b",
        r"\bendive\b", r"\bwatercress\b", r"\bswiss chard\b",
        r"\bdaikon\b", r"\btaro\b", r"\bchilli\b", r"\bchili\b",
        r"\bbell pepper\b", r"\bgarlic\b", r"\bginger\b",
        r"\bfresh basil\b", r"\bfresh coriander\b",
        r"\bfresh parsley\b", r"\bfresh thyme\b",
        r"\blemon grass\b|\blemongrass\b",
        r"\bcurry leaf\b|\bcurry leaves\b",
        r"\bbay leaf\b|\bbay leaves\b", r"\bshallot\b",
        r"\bmushroom\b", r"\btruffles?\b", r"\bmorel\b",
        r"\bporcini\b", r"\bportobello\b",
    ]),

    ("Fruits", [
        r"\bapple\b", r"\bbanana\b", r"\borange\b", r"\bmango\b",
        r"\bgrapes?\b", r"\bpineapple\b", r"\bpapaya\b",
        r"\bguava\b",
        r"\bcoconut\b(?!.*(milk|oil|cream))",
        r"\blemon\b", r"\blime\b", r"\bstrawberr\b",
        r"\bkiwi\b", r"\bpomegranate\b|\banar\b",
        r"\bfig\b", r"\bdates?\b(?!.*\bdry\b)", r"\bdragon fruit\b",
        r"\bavocado\b", r"\bpear\b", r"\bplum\b", r"\bpeach\b",
        r"\bcherry\b", r"\bberries?\b", r"\bblueberr\b",
        r"\braspberr\b", r"\bblackberr\b", r"\bgooseberr\b",
        r"\bwatermelon\b", r"\bmuskmelon\b", r"\btamarind\b",
        r"\bjackfruit\b", r"\blychee\b|\blitchi\b",
        r"\bchestnut\b", r"\bchikoo\b|\bsapota\b",
        r"\bcustard apple\b", r"\bstar fruit\b", r"\bpassion fruit\b",
        r"\bpersimmon\b", r"\bquince\b",
        r"\bapricot\b(?!.*(dry|dried|jam))",
        r"\bmangostein\b|\bmangosteen\b",
        r"\brambutan\b", r"\blongan\b",
    ]),

    # ═══════════════════ FOOD — Pantry ═══════════════════

    ("Dry Fruits & Nuts", [
        r"\balmond\b", r"\bcashew\b|\bcashewnut\b",
        r"\bpistachio\b|\bpista\b", r"\bwalnut\b",
        r"\bpecan\b", r"\bhazelnut\b", r"\bpine nut\b",
        r"\bdry fig\b|\bfigs\b.*\bdried\b",
        r"\bdry apricot\b|\bdried apricot\b",
        r"\bdry fruit\b", r"\bdried fruit\b",
        r"\braisin\b", r"\bcurrant\b", r"\bsultan\w+\b",
        r"\bdates?\b.*\bdried\b|\bdried\b.*\bdates?\b",
        r"\bprune\b", r"\bdesiccated\b", r"\bmixed nuts?\b",
    ]),

    ("Spices & Condiments", [
        r"\bspice\b", r"\bajwain\b", r"\bamchoor\b",
        r"\bcardamom\b|\belaichi\b",
        r"\bblack pepper\b", r"\bwhite pepper\b",
        r"\bcinnamon\b|\bdal chini\b", r"\bcloves?\b",
        r"\bnutmeg\b", r"\bmace\b", r"\bstar anise\b",
        r"\bsaffron\b", r"\bvanilla\b",
        r"\bcumin\b|\bjeera\b",
        r"\bcoriander seed\b|\bdhania\b",
        r"\bchilli powder\b|\bred chilli\b|\bchilly powder\b",
        r"\bturmeric\b|\bhaldi\b", r"\bfenugreek\b|\bmethi seed\b",
        r"\bmustard seed\b", r"\bfennel seed\b|\bsaunf\b",
        r"\bkasoori\b", r"\basafoetida\b|\bhing\b",
        r"\bpaprika\b", r"\bmasala\b",
        r"\bsoy sauce\b|\bsoya sauce\b",
        r"\bfish sauce\b", r"\boyster sauce\b",
        r"\bteriyaki\b", r"\bbarbecue sauce\b|\bbbq sauce\b",
        r"\bhoisin\b", r"\bdark soy\b",
        r"\bsweet chili sauce\b|\bsweet chilli sauce\b",
        r"\bvinegar\b", r"\bketchup\b",
        r"\bmayonnaise\b|\bmayo\b",
        r"\bmustard paste\b|\bdijon\b",
        r"\bworcestershire\b", r"\btabasco\b", r"\bsriracha\b",
        r"\bchilli sauce\b", r"\bblack bean sauce\b",
        r"\bpesto\b", r"\bsalsa\b", r"\bguacamole\b",
        r"\bhummus\b", r"\btahini\b", r"\bbalsamic\b",
        r"\bolive oil\b", r"\bvegetable oil\b|\bcooking oil\b",
        r"\bcoconut oil\b", r"\bsunflower oil\b",
        r"\bsesame oil\b", r"\bcanola oil\b",
        r"\bgroundnut oil\b", r"\bpeanut butter\b",
        r"\bjam\b", r"\bmarmalade\b", r"\bhoney\b",
        r"\bmaple syrup\b", r"\bagave\b",
        r"\bsugar\b", r"\bcastor sugar\b",
        r"\bicing sugar\b", r"\bbrown sugar\b",
        r"\bsalt\b(?!.*(lamp|bath|laundry))",
        r"\bsea salt\b", r"\bblack salt\b",
    ]),

    ("Pulses & Rice", [
        r"\brice\b", r"\bpulse\b", r"\bdal\b|\bdhal\b",
        r"\blentil\b", r"\bchanna\b|\bchana\b|\bchickpea\b",
        r"\bkabuli\b", r"\blobia\b", r"\bmasoor\b",
        r"\bmoong\b|\bmung\b", r"\btoor\b", r"\burad\b",
        r"\brajma\b|\bkidney bean\b", r"\bbaked beans\b",
        r"\bblack bean\b", r"\bbasmati\b", r"\barborio\b",
        r"\bjasmine rice\b", r"\bbrown rice\b",
        r"\bwild rice\b", r"\bboiled rice\b", r"\bpoha\b",
    ]),

    ("Flour, Grains & Baking", [
        r"\bflour\b", r"\bmaida\b", r"\batta\b", r"\bwheat\b",
        r"\bcornflour\b|\bcornstarch\b",
        r"\bbesan\b", r"\bsemolina\b|\bsuji\b|\brava\b",
        r"\bpolenta\b", r"\boats?\b(?=.*\bfood\b)",
        r"\bquinoa\b", r"\bcouscous\b", r"\bbulgur\b", r"\bbarley\b",
        r"\bbread\b", r"\bbread crumbs?\b", r"\bpanko\b",
        r"\bbaguette\b", r"\bciabatta\b", r"\bfocaccia\b",
        r"\bpita\b", r"\bnaan\b", r"\bpav\b",
        r"\bbaking powder\b", r"\bbaking soda\b",
        r"\byeast\b", r"\bgelatin\b|\bgelatine\b",
        r"\bagar agar\b", r"\bpectin\b",
        r"\bcocoa\b", r"\bchocolate\b",
        r"\bwafer\b", r"\bbiscuit\b", r"\bcookie\b",
        r"\bpastry\b", r"\btart shell\b",
        r"\bfilo pastry\b|\bphyllo\b", r"\bpuff pastry\b",
        r"\bcroissant\b", r"\bdoughnut\b|\bdonut\b",
        r"\bcake mix\b", r"\bcake flour\b", r"\bicing\b",
        r"\bfondant\b", r"\bamaranth\b",
        r"\bragi\b", r"\bjaggery\b",
    ]),

    ("Pasta & Noodles", [
        r"\bpasta\b", r"\bspaghetti\b", r"\bpenne\b", r"\bfusilli\b",
        r"\brigatoni\b", r"\blasagna\b|\blasagne\b",
        r"\bfettuccine\b", r"\btortellini\b", r"\bravioli\b",
        r"\bgnocchi\b", r"\borzo\b", r"\bfarfalle\b",
        r"\bcalamarata\b", r"\borecchiette\b", r"\bpappardelle\b",
        r"\bnoodle\b", r"\budon\b", r"\bsoba\b",
        r"\bramen\b", r"\bvermicelli\b",
    ]),

    ("Grocery & Pantry", [
        r"\bgrocery\b", r"\btinned\b", r"\bcanned\b",
        r"\bpreserv\b", r"\bpickle\b", r"\bchutney\b",
        r"\bjelly\b", r"\bcompote\b", r"\bpate\b",
        r"\bfoie gras\b", r"\btruffle paste\b",
        r"\bsun dried\b", r"\bkalamata\b", r"\bolive\b",
        r"\bcaper\b", r"\bstock cube\b|\bbouillon\b",
        r"\bbroth\b", r"\bconsomme\b",
        r"\bdemiglace\b|\bdemi.glace\b",
        r"\btomato puree\b|\btomato paste\b|\btomato sauce\b",
        r"\bpassata\b", r"\bgarlic paste\b|\bginger garlic paste\b",
        r"\bdressing\b", r"\bvinaigrette\b", r"\bcaesar dressing\b",
        r"\bthousand island\b", r"\bwasabi\b",
        r"\bpickled\b", r"\bbrined\b",
        r"\bcoconut cream\b", r"\bprotein\b.*\bpowder\b",
        r"\bprotein\b.*\bbar\b", r"\bsnack\b", r"\bprovision\b",
    ]),

    # ═══════════════════ TABLEWARE ═══════════════════

    ("Chinaware & Crockery", [
        r"\bchinaware\b", r"\bcrockery\b", r"\bporcelain\b",
        r"\bbone china\b",
        r"\bceramics?\b.*\b(plate|bowl|cup|mug|dish)\b",
        r"\b(plate|bowl|cup|mug|dish)\b.*\bceramic\b",
        r"\bteapot\b", r"\bcoffee pot\b",
        r"\bsoup bowl\b|\bsoup cup\b",
        r"\bbiryani pot\b", r"\bserving bowl\b",
        r"\bbutter dish\b", r"\bsauce boat\b", r"\bgravy boat\b",
        r"\bdessert plate\b", r"\bdinner plate\b", r"\bside plate\b",
        r"\bcasserole dish\b",
        r"\bcup\b.*\bsaucer\b|\bsaucer\b.*\bcup\b",
        r"\bcoupe bowl\b",
    ]),

    ("Glassware", [
        r"\bglassware\b",
        r"\bglass\b.*\b(ml|beer|wine|cocktail|water|whisky|shot|tumbler|goblet|martini)\b",
        r"\b(beer|wine|cocktail|water|whisky|shot|tumbler|goblet|martini)\b.*\bglass\b",
        r"\bhighball\b", r"\bold fashioned glass\b",
        r"\bcarafe\b", r"\bdecanter\b",
        r"\bcoupe glass\b|\bcoupe\b", r"\bflute\b.*\bglass\b",
        r"\bpasabahce\b", r"\blsa\b.*\bglass\b",
    ]),

    ("Silverware & Cutlery", [
        r"\bsilverware\b", r"\bcutlery\b", r"\bepns\b",
        r"\bknife\b|\bknives\b", r"\bfork\b(?!.*\bcarving\b)",
        r"\bspoon\b", r"\bladle\b", r"\btong\b",
        r"\bservice spoon\b", r"\bsalad server\b",
        r"\bcake server\b", r"\bice tong\b", r"\bice bucket\b",
        r"\bbread basket\b",
        r"\bbutter knife\b", r"\bfish knife\b|\bfish fork\b",
        r"\bsoup spoon\b", r"\bteaspoon\b",
        r"\bsilver plated\b", r"\bsteak knife\b",
    ]),

    ("Kitchen Utensils", [
        r"\butensils?\b", r"\bcookware\b", r"\bwok\b",
        r"\bsaute pan\b", r"\bfry pan\b|\bfrying pan\b",
        r"\bcasserole\b(?!.*\bdish\b)",
        r"\bpressure cooker\b",
        r"\bgastronorm\b|\bGN tray\b", r"\bhotel pan\b",
        r"\bbain marie\b", r"\bchafing dish\b",
        r"\bcolander\b|\bstrainer\b",
        r"\bmeasuring cup\b|\bmeasuring jug\b",
        r"\bwhisk\b", r"\bspatula\b|\bturner\b",
        r"\bpeeler\b", r"\bgrater\b", r"\bmandoline\b",
        r"\bcutting board\b|\bchopping board\b",
        r"\bmixing bowl\b", r"\bdough cutter\b",
        r"\bpastry cutter\b", r"\bpiping bag\b",
        r"\bcandyfloss stick\b", r"\bchopstick\b",
        r"\bcutlery pouch\b",
        r"\baluminium foil\b|\bfin foil\b",
        r"\bcling wrap\b|\bcling film\b",
        r"\btoothpick\b", r"\bskewer\b",
        r"\bdisposable\b.*\b(cup|plate|cutlery|tray)\b",
        r"\bcoffee filter\b",
        r"\blighter\b.*\blong\b|\bkitchen lighter\b",
    ]),

    # ═══════════════════ HOUSEKEEPING ═══════════════════

    ("Room Linen", [
        r"\blinen\b", r"\bbedsheet\b|\bbed sheet\b",
        r"\btowel\b", r"\bblanket\b", r"\bduvet\b",
        r"\bpillow case\b|\bpillowcase\b",
        r"\bcurtain\b", r"\bdrape\b",
        r"\btable cloth\b|\btablecloth\b",
        r"\bnapkin\b",
        r"\btissue\b(?!.*\bsoft tissue\b|\btissue\b.*\bface\b)",
        r"\bmattress\b", r"\bmattress topper\b", r"\bpillow\b",
        r"\bbath robe\b|\bbathrobe\b|\brobe\b",
        r"\bslippers?\b",
        r"\bbeach towel\b|\bpool towel\b|\bhand towel\b|\bface towel\b",
        r"\blaundry bag\b", r"\bhanger\b",
        r"\bgarment cover\b", r"\blaundry envelope\b",
    ]),

    ("Laundry Equipment & Chemicals", [
        r"\blaundry\b.*\b(equipment|machine|dryer|washer|press)\b",
        r"\btumble dryer\b", r"\bwashing machine\b",
        r"\bperchloroethylene\b", r"\blaundry chemical\b",
        r"\boxalic acid\b", r"\bsodium hydrosulphite\b",
        r"\bfabric softener\b|\bfabric conditioner\b",
        r"\blaundry starch\b",
        r"\bair cylinder\b.*\bdryer\b",
        r"\bsteam gun\b.*\bdry\b",
    ]),

    ("Housekeeping Supplies", [
        r"\bhousekeeping\b", r"\bguest supply\b|\bguest supplies\b",
        r"\bameniti\b", r"\btoiletri\b",
        r"\bsoap\b(?!.*(dish|detergent|powder).*\bclean)",
        r"\bshampoo\b",
        r"\bhair conditioner\b|\bconditioner\b.*\bhair\b",
        r"\btoothbrush\b", r"\btoothpaste\b",
        r"\bbath salt\b", r"\bbath kit\b",
        r"\bshaving\b", r"\bafter shave\b|\baftershave\b",
        r"\bsunscreen\b", r"\bbody lotion\b|\bskin lotion\b",
        r"\bbody wash\b|\bshower gel\b", r"\bface wash\b",
        r"\bapology card\b", r"\bwelcome card\b",
        r"\bdo not disturb\b", r"\broom directory\b",
        r"\bkey card holder\b", r"\btent card\b",
        r"\bcoaster\b", r"\bmini bar\b",
        r"\bbath\b.*\brug\b|\brug\b.*\bbath\b",
        r"\bmat\b.*\b(bath|anti.?skid|door)\b",
        r"\b(bath|anti.?skid|door)\b.*\bmat\b",
        r"\bshower cap\b", r"\bearplug\b",
        r"\bsewing kit\b", r"\bshoe horn\b",
        r"\bshoe shine\b|\bshoe polish\b|\bshoe bag\b",
        r"\bcotton buds?\b", r"\btissue box\b",
        r"\bvanity kit\b", r"\bdental kit\b", r"\bshaving kit\b",
        r"\brobes?\b.*\bhook\b|\btowel ring\b",
        r"\btoothbrush holder\b", r"\bsoap dish\b",
        r"\btoilet brush\b", r"\btoilet roll holder\b",
        r"\bbaggage tag\b", r"\btongue cleaner\b",
        r"\balarm clock\b",
    ]),

    # ═══════════════════ ENGINEERING ═══════════════════

    ("Electrical Items", [
        r"\belectrical\b", r"\bbulb\b", r"\btube light\b",
        r"\bflood.?light\b", r"\bspot.?light\b", r"\bdown.?light\b",
        r"\bled\b.*\b(light|lamp|strip|panel|tube|bulb|fixture|fitting)\b",
        r"\b(light|lamp|tube|bulb|fixture)\b.*\bled\b",
        r"\bhalogen\b", r"\bCFL\b", r"\bfluorescent\b",
        r"\bballast\b", r"\bchoke\b",
        r"\bwire\b(?!.*(laundry|alarm))",
        r"\bcable\b(?!.*(laundry|audio|hdmi))",
        r"\bswitch\b(?!.*(network|soft))",
        r"\bsocket\b|\boutlet\b", r"\bplug\b",
        r"\bmcb\b", r"\belcb\b|\brccb\b", r"\bfuse\b",
        r"\bDB board\b|\bpanel board\b|\bjunction box\b",
        r"\btransformer\b", r"\binverter\b",
        r"\bups\b(?!.*(computer))", r"\bvoltage\b", r"\bstabilizer\b",
        r"\bcontactor\b", r"\brelay\b",
        r"\bmotion sensor\b|\boccupancy sensor\b",
        r"\binsulation tape\b", r"\bconduit\b",
        r"\bearth\b.*\bcable\b|\bearthing\b",
        r"\bCCTV\b", r"\bintercom\b", r"\btelephone\b",
        r"\bPA system\b", r"\bamplifier\b",
        r"\bspeaker\b(?!.*(audio.video))",
        r"\bbattery\b(?!.*(car|vehicle|generator))",
        r"\bcharger\b", r"\badapter\b",
        r"\bextension\b.*\bcord\b", r"\bpower strip\b",
        r"\bbulb\b.*\btube\b|\btube\b.*\bbulb\b",
        r"\belectricals?\b",
    ]),

    ("Air Conditioning / HVAC", [
        r"\bair.?condition\b", r"\ba\.?c\.\b",
        r"\bHVAC\b", r"\bVRF\b", r"\bVAV\b",
        r"\bAHU\b", r"\bFCU\b", r"\bfan coil\b",
        r"\bchiller\b", r"\bcooling\b",
        r"\brefrigerant\b", r"\bfreon\b",
        r"\bR.22\b|\bR22\b|\bR.410\b|\bR410\b|\bR134a\b",
        r"\bduct\b(?!.*(plumb|pipe))", r"\bair handl\b",
        r"\bventilation\b", r"\bblower\b",
        r"\bsplit unit\b", r"\bair handling unit\b",
        r"\bdiffuser\b(?!.*(fragrance|scent))",
        r"\bthermostat\b|\bthermostate?\b",
        r"\bfan motor\b", r"\bcondenser\b",
        r"\bevaporator coil\b", r"\brefrigeration\b",
        r"\bcold room\b", r"\bwalk in\b.*\bcold\b",
        r"\bfreeze?r\b(?!.*(food|kitchen))",
    ]),

    ("Fire Fighting Equipment", [
        r"\bfire\b.*\b(extinguish|hydrant|sprinkler|hose|alarm|detector|panel|pump|door|cabinet|safety|suppres|fighting)\b",
        r"\b(extinguish|hydrant|sprinkler|hose reel|smoke detector|heat detector)\b",
        r"\bextinguisher\b",
        r"\bemergency light\b", r"\bexit sign\b",
        r"\bFLS\b", r"\bfire life safety\b", r"\blife safety\b",
        r"\bfire fighter\b|\bfire fighting\b",
    ]),

    ("Plumbing & Sanitary", [
        r"\bplumbing\b", r"\bsanitary\b",
        r"\bpipe\b(?!.*(audio|hdmi|PA))",
        r"\bvalve\b", r"\btap\b(?=.*\b(water|plumb|sanit)\b)",
        r"\bfaucet\b", r"\belbow\b", r"\bflange\b",
        r"\bseal\b.*\bpipe\b", r"\bgasket\b",
        r"\bdrainage\b", r"\bmanhole\b",
        r"\bbasin\b", r"\bsink\b",
        r"\btoilet\b", r"\bcommode\b", r"\bflush\b", r"\bcistern\b",
        r"\bseat cover\b.*\btoilet\b|\btoilet\b.*\bseat\b",
        r"\bshower\b(?!.*(gel|cap))",
        r"\bbath tub\b|\bbathtub\b", r"\burinal\b",
        r"\bbidet\b", r"\bfloat ball\b", r"\bstopcock\b",
        r"\bball valve\b|\bgate valve\b|\bcheck valve\b",
        r"\bpressure gauge\b", r"\bwater meter\b",
        r"\bpvc pipe\b|\bcpvc\b|\bppr pipe\b",
        r"\bgi pipe\b|\bci pipe\b|\bms pipe\b",
        r"\bsump\b", r"\bwater\b.*\bpump\b|\bpump\b.*\bwater\b",
        r"\boverhead tank\b", r"\bsump pump\b",
        r"\bsubmersible pump\b", r"\bsewage\b",
        r"\bSTP\b", r"\bgrease trap\b",
        r"\bfloor drain\b|\bdrain cover\b",
        r"\bpipe fitting\b|\bpipe bracket\b",
        r"\bwater heater\b|\bgeyser\b",
        r"\bbooster pump\b",
    ]),

    ("Generator & Machinery", [
        r"\bgenerator\b", r"\bdg set\b|\bD\.G\.\b",
        r"\balternator\b", r"\bengine\b",
        r"\bmotor\b(?!.*(motor vehicle))",
        r"\bpump\b(?!.*(water|fire|laundry))",
        r"\bcompressor\b(?!.*(AC|air condition))",
        r"\bgearbox\b", r"\bdiesel\b",
        r"\bboiler\b", r"\bsteam boiler\b",
        r"\bhot water generator\b",
        r"\basbestos\b", r"\bheat proof cement\b",
        r"\blubricat\b", r"\bgrease\b.*\bmotor\b",
        r"\bfuel tank\b|\bdiesel tank\b",
        r"\bboilers?\b",
    ]),

    ("Furniture & Fixtures", [
        r"\bfurniture\b", r"\bchair\b", r"\btable\b",
        r"\bsofa\b", r"\bbed\b(?!.*(room|sheet|cover))",
        r"\bstool\b", r"\bcabinet\b(?!.*(electrical|fire))",
        r"\bwardrobe\b", r"\bdesk\b",
        r"\bshelf\b|\bshelving\b|\bshelves\b",
        r"\bbookcase\b", r"\bmirror\b",
        r"\bheadboard\b", r"\bdivan\b", r"\bsettee\b",
        r"\bbench\b", r"\bsunlounger\b|\bsun lounger\b",
        r"\bdeck chair\b|\bpool chair\b",
        r"\bnightstand\b|\bnight stand\b", r"\bside table\b",
        r"\bcoffee table\b", r"\bdining table\b",
        r"\bbar stool\b", r"\bbar counter\b",
        r"\bfiling cabinet\b",
        r"\btv unit\b|\bTV console\b",
        r"\barmchair\b|\barm chair\b", r"\brecliner\b",
        r"\bbanquet chair\b|\bbanquet table\b",
        r"\bfolding chair\b|\bfolding table\b",
        r"\btrestle table\b", r"\bpodium\b",
        r"\blectern\b", r"\breception desk\b|\bwelcome desk\b",
        r"\bbar\b.*\bstool\b",
        r"\bscreen partition\b|\broom divider\b",
        r"\bplastic\b.*\b(chair|table)\b",
        r"\bjunior suite\b.*\bfurniture\b",
    ]),

    ("Carpentry, Hardware & Tools", [
        r"\bcarpent\b", r"\bhardware\b",
        r"\btools?\b(?!.*(IT|software|computer))",
        r"\bhinge\b", r"\bscrew\b", r"\bnail\b",
        r"\bbolt\b", r"\bwrench\b",
        r"\bdrill\b", r"\bsaw\b", r"\bhammer\b",
        r"\bchisel\b", r"\bplier\b", r"\bspanner\b",
        r"\bscrewdriver\b|\bscrew driver\b",
        r"\bglue\b", r"\badhesive\b",
        r"\bsilicon seal\b|\bsilicone\b",
        r"\bsealant\b", r"\bepoxy\b", r"\bweld\b",
        r"\bangle grinder\b", r"\bpower tool\b",
        r"\bmeasuring tape\b",
        r"\baluminium\b.*\b(sheet|profile|bar)\b",
        r"\bmild steel\b|\bms\b.*\b(sheet|plate|angle|channel|rod)\b",
        r"\bflat bar\b", r"\bi beam\b|\bi\.beam\b",
        r"\bangle iron\b|\bms angle\b",
        r"\bchequered plate\b", r"\bsteel rod\b",
        r"\bglass\b.*\b(6mm|4mm|plain|tempered)\b",
        r"\bacrylic\b",
        r"\bpadlock\b|\bpad lock\b",
        r"\bdoor\b.*\block\b|\block\b.*\bdoor\b",
        r"\bdoor closer\b", r"\bdoor stopper\b",
        r"\bdoor handle\b|\bdoor knob\b", r"\bhandrail\b",
        r"\blatche?s?\b",
        r"\baldrop\b", r"\btower bolt\b",
        r"\bscaffold\b",
        r"\bsafety helmet\b|\bsafety shoe\b|\bsafety harness\b",
    ]),

    ("Painting & Civil Works", [
        r"\bpaint\b", r"\bpainting\b", r"\bemulsion\b",
        r"\bprimer\b", r"\bputty\b", r"\bcement\b",
        r"\bwhitewash\b", r"\bpolish\b(?!.*(silver|cutlery|shoe))",
        r"\bvarnish\b", r"\blacquer\b",
        r"\bthinner\b", r"\bturpentine\b",
        r"\benamel\b", r"\bwoodstain\b|\bwood stain\b",
        r"\btextured paint\b", r"\bwallpaper\b",
        r"\bcivil\b", r"\btile\b",
        r"\bmarble\b", r"\bgranite\b", r"\bflooring\b",
        r"\bmortar\b", r"\bgrout\b", r"\bplaster\b",
        r"\bmasonry\b", r"\bpaving\b",
        r"\bconcrete\b", r"\bfalse ceil\b|\bdrop ceil\b",
        r"\bplasterboard\b|\bgypsum\b",
        r"\bwaterproof\b.*\b(coat|paint|seal)\b",
    ]),

    ("Cleaning Chemicals", [
        r"\bcleaning\b.*\bchemical\b", r"\bchemical\b.*\bcleaning\b",
        r"\bphenyl\b", r"\bcleaner\b",
        r"\bdetergent\b", r"\bdisinfectant\b",
        r"\bsanitizer\b|\bsanitiser\b", r"\bbleach\b",
        r"\bdegreaser\b", r"\bdescaler\b",
        r"\btoilet\b.*\bcleaner\b", r"\bfloor cleaner\b",
        r"\bglass cleaner\b", r"\boven cleaner\b",
        r"\bcarpet cleaner\b", r"\bstainless steel cleaner\b",
        r"\brust remover\b", r"\bscale remover\b",
        r"\bCIF\b", r"\bharpic\b", r"\bdomex\b",
        r"\binsecticide\b", r"\bpesticide\b(?!.*(garden))",
        r"\bpest\b.*\bcontrol\b",
        r"\bmop\b", r"\bbroom\b", r"\bscrubber\b",
        r"\bdustbin\b",
        r"\bwaste bag\b|\bgarbage bag\b|\bbin liner\b",
        r"\bsponge\b", r"\bscouring pad\b|\bscouring powder\b",
        r"\bwiper\b", r"\bsqueegee\b",
        r"\bmicrofibre\b|\bmicrofiber\b",
        r"\bcleaning cloth\b", r"\bduster\b",
        r"\bvacuum\b", r"\bfly trap\b",
    ]),

    # ═══════════════════ STAFF & ADMIN ═══════════════════

    ("Uniform & Apparel", [
        r"\buniform\b", r"\bkurta\b", r"\bpayjama\b|\bpajama\b",
        r"\bapron\b", r"\bchef coat\b|\bchef jacket\b",
        r"\bchunni\b|\bchunn?i\b",
        r"\bcap\b.*\b(leela|hotel|uniform)\b",
        r"\bt.?shirt\b.*\bleela\b|\bleela\b.*\bt.?shirt\b",
        r"\braincoat\b|\brain coat\b",
        r"\bumbrella\b.*\b(staff|csr)\b",
        r"\bsaree?\b|\bsari\b",
        r"\bshoes?\b.*\b(uniform|derby|staff)\b",
    ]),

    ("Stationery & Printing", [
        r"\bstationery\b", r"\bprinting\b",
        r"\bA4\b.*\bpaper\b|\bpaper\b.*\bA4\b",
        r"\bthermal roll\b",
        r"\benvelope\b", r"\bstapler\b",
        r"\bregisters?\b", r"\bnotebook\b", r"\bnotepads?\b",
        r"\bpen\b(?!.*\bguest\b)", r"\bpencil\b",
        r"\bmarker\b", r"\bhighlighter\b",
        r"\bball.?pen\b|\bball point\b",
        r"\bink\b.*\bcartridge\b|\bprinter\b.*\bcartridge\b",
        r"\btoner\b", r"\bbrochure\b", r"\bflyer\b",
        r"\bbanner\b", r"\bsignage\b",
        r"\bnewspaper\b", r"\bmagazine\b",
        r"\bcollateral\b", r"\bpaper supplies?\b",
    ]),

    ("Medical & First Aid", [
        r"\bmedical\b", r"\bfirst aid\b", r"\bmedicine\b",
        r"\bbandage\b", r"\bcotton roll\b",
        r"\bsyringe\b", r"\bglucometer\b", r"\bstethoscope\b",
        r"\bdressing\b.*\bwound\b|\bwound\b.*\bdressing\b",
        r"\bantiseptic\b", r"\bdettol\b", r"\bsavlon\b",
        r"\blatex gloves?\b", r"\bsurgical\b",
        r"\bparacetamol\b", r"\bantacid\b", r"\bORS\b",
        r"\blifesaving\b",
    ]),

    ("Spa & Salon", [
        r"\bspa\b", r"\bsalon\b",
        r"\bmassage\b.*\boil\b|\boil\b.*\bmassage\b",
        r"\bbody scrub\b|\bbody wrap\b",
        r"\bfacial\b(?!.*(tiss))", r"\bpedicure\b",
        r"\bkerastase\b", r"\bhair serum\b|\bhair mask\b",
        r"\bnail polish\b", r"\bessential oil\b",
        r"\baromatherap\b", r"\btruefit\b",
        r"\bgym\b.*\b(equipment|suppl)\b",
        r"\btreadmill\b", r"\bdumbbell\b",
        r"\byoga mat\b",
        r"\bswimming\b.*\bpool\b",
        r"\bpool\b.*\bchemical\b|\bchlorine\b",
    ]),

    ("Floral & Decoration", [
        r"\bfloral\b", r"\bflower\b",
        r"\bdecoration\b|\bdecorat\b",
        r"\bcandle\b", r"\brigbon\b|\bribbon\b",
        r"\bballoon\b", r"\bgift box\b|\bgift bag\b",
        r"\bgift wrap\b|\bwrapping\b",
        r"\bvase\b", r"\botchid\b|\borchid\b",
        r"\bbougainvillea\b",
        r"\brose\b.*\bflower\b|\bflower\b.*\brose\b",
        r"\bcentrepiece\b|\btable centre\b",
        r"\bhorticulture\b", r"\blandscape\b",
        r"\bplant\b", r"\btree\b.*\bcutting\b",
        r"\bsoil\b.*\bgarden\b", r"\bfertilizer\b|\bfertiliser\b",
        r"\blawn mower\b", r"\bpot\b.*\bgarden\b",
        r"\bceramic pot\b.*\bgarden\b",
    ]),

    ("Computer & IT", [
        r"\bcomputer\b", r"\blaptop\b", r"\bdesktop\b",
        r"\bipad\b", r"\bkeyboard\b", r"\bmouse\b",
        r"\bmonitor\b", r"\bprinter\b", r"\bscanner\b",
        r"\bserver\b", r"\bnetwork\b.*\b(switch|device|rack)\b",
        r"\brouter\b", r"\bfirewall\b", r"\bPOS\b",
        r"\bwifi\b|\bwi.?fi\b", r"\bsoftware\b",
        r"\blicence\b|\blicense\b",
        r"\bAMC\b.*\bcomputer\b",
        r"\bhard disk\b|\bHDD\b|\bSSD\b",
        r"\bUSB\b(?!.*\bcomputer\b)",
        r"\btoner\b.*\bprinter\b",
    ]),

    ("Audio / Video Equipment", [
        r"\baudio\b", r"\bvideo\b", r"\bprojector\b",
        r"\bprojection screen\b",
        r"\btelevision\b", r"\bled\b.*\btv\b|\btv\b.*\bled\b",
        r"\bDVD player\b", r"\bset.?top box\b",
        r"\bPA\b.*\bsystem\b", r"\bmicrophone\b",
        r"\bsound\b.*\bsystem\b", r"\bstage light\b",
        r"\bfogger\b", r"\bhdmi\b",
        r"\bsubwoofer\b", r"\bwireless\b.*\bmicrophone\b",
    ]),

    ("Vehicles & Transport", [
        r"\bvehicle\b", r"\bboat\b", r"\btyres?\b",
        r"\bbrake pad\b", r"\bengine oil\b|\boil\b.*\bengine\b",
        r"\bcar wash\b", r"\bmotor vehicle\b",
    ]),
]


_COMPILED_RULES = [
    (cat, [re.compile(pat, re.IGNORECASE) for pat in patterns])
    for cat, patterns in CATEGORY_RULES
]


# ===================== NEW HYBRID CLASSIFIER =====================

def classify_item(name: str) -> str:
    """
    Classification order:
    1. Learned ERP knowledge (highest priority)
    2. Regex rules (fallback)
    """

    if not isinstance(name, str) or not name.strip():
        return "Uncategorized"

    # ---------- 1) KNOWLEDGE-BASED CLASSIFICATION ----------
    learned = predict_category_from_knowledge(name)
    if learned is not None:
        return learned

    # ---------- 2) FALLBACK TO YOUR EXISTING RULES ----------
    for category, patterns in _COMPILED_RULES:
        for pat in patterns:
            if pat.search(name):
                return category

    return "Uncategorized"