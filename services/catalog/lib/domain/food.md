---
midad: "0.1"
module: food
---

# جدول الأكل المصري

الجدول المحلي اللي كل الخدمات بتتكي عليه. كل سطر:

    الاسم | الوحدة | السعرات للحصة | أسماء تانية | جرامات الحصة

الجرامات هي اللي بتخلي «نص كيلو فراخ» و«٢٠٠ جرام رز» ينفعوا: الكمية بتتحول
لجرامات، والجرامات بتتحول لحصص من الجدول. كل الأرقام تقديرية.

الجدول المحضّر بيقعد في الذاكرة طول عمر العملية: بيتغطى من نفسه بعد أي نشر،
لأن الجدول نفسه مصدره الملف ده، فأي تغيير فيه معناه restart. ممنوع يتضاف
`persist:` للملف ده، وإلا الحالة هتتحمّل من الديسك وتبقى بايتة.

```state
prepared_ready: number = 0
prepared_rows: list = []
known_ready: number = 0
known_words: map = {}
```

```fn
function table(): list {
  return [
    "فول مدمس|طبق|275|فول,فول بالزيت,فول بالزيت الحار,فول مدمس بالزيت,فول مدمس,فول مصري,fava beans,foul medames|250|110|USDA FDC|173753|عالي",
    "طعمية|قرص|60|طعميه,فلافل,فلافل مقليه,falafel,t3meya,ta3meya|35|171|بيت||منخفض",
    "بسطرمة|حصة|120|بسطرمه,بسطرمة بالبيض,pastirma,~basterma|40|300|بيت||منخفض",
    "بيض مسلوق|حبة|78|بيض,بيضه مسلوقه,بيض مسلوق,boiled egg,egg|50|155|USDA FDC|173424|عالي",
    "بيض مقلي|حبة|108|بيضه مقليه,اومليت,بيض مقلي,fried egg|55|196|USDA FDC|173423|عالي",
    "بيض عيون|حبة|95|بيض مقلي عيون,بيض عيون,sunny side up eggs,fried egg|100|95|بيت||منخفض",
    "بيض بالطماطم|طبق|180|شكشوكه بالبيض,عجة,بيض بالطماطم,شكشوكة,eggs with tomato|250|72|بيت||منخفض",
    "اومليت بالجبنة|طبق|174|اومليت بالجبنه,عجة بالجبنة,cheese omelette,omelette|200|87|بيت||منخفض",
    "جبنة بيضاء|قطعة|90|جبنه,جبنه بيضا,جبنه بيضاء,جبن أبيض,white cheese,cheese|30|300|بيت||منخفض",
    "جبنة قريش|طبق|120|قريش,جبنه قريش,جبن قريش,cottage cheese|150|80|بيت||منخفض",
    "جبنة رومي|قطعة|110|رومي,جبنه رومي,جبن رومي,romano cheese|30|367|بيت||منخفض",
    "جبنة شيدر|قطعة|123|شيدر,جبنه شيدر,جبن شيدر,cheddar,cheddar cheese|30|410|USDA FDC|170899|عالي",
    "جبنة موزاريلا|حصة|120|موزاريلا,موتزاريلا,جبنه موزاريلا,جبن موزاريلا,mozzarella|40|299|USDA FDC|170845|عالي",
    "جبنة فيتا|قطعة|80|فيتا,جبنه فيتا,جبن فيتا,feta,feta cheese|30|267|بيت||منخفض",
    "جبنة براميلي|قطعة|105|براميلي,جبنه براميلي,جبن براميلي,~baramily cheese,processed cheese|100|105|بيت||منخفض",
    "لبنة|حصة|70|لبنه,labneh,strained yogurt|40|175|بيت||منخفض",
    "جبنة بالطماطم|طبق|160|جبنه بالطماطم,جبن بالطماطم,cheese with tomato|150|107|بيت||منخفض",
    "عيش بلدي|رغيف|236|عيش,خبز,عيش بلدى,خبز بلدي,عيش اسمر,خبز اسمر,baladi bread,brown bread,pita|90|262|USDA FDC|174916|عالي",
    "عيش فينو|رغيف|160|فينو,عيش ابيض,خبز فينو,white bread,roll|80|200|بيت||منخفض",
    "عيش سن|رغيف|150|خبز سن,~sen bread,bread|70|214|بيت||منخفض",
    "عيش توست|شريحة|72|توست,خبز توست,toast,white toast|25|290|USDA FDC|174925|عالي",
    "عيش بالجبنة|ساندوتش|260|عيش بالجبنه,خبز بالجبن,cheese sandwich,bread with cheese|150|173|بيت||منخفض",
    "ساندوتش لحمة بالجبنة|ساندوتش|425|ساندوتش لحمة بالجبنه,سندوتش لحمة بالجبنة,سندوتش لحمة بالجبنه,ساندوتش لحمة,سندوتش لحمة,لحمة بالجبنة,meat and cheese sandwich,beef cheese sandwich|200|213|بيت||منخفض",
    "فطير مشلتت|قطعة|400|فطير,فطيرة,فطير مشلتت,~feteer,fatir|200|200|بيت||منخفض",
    "فطير باللحمة|قطعة|480|فطير باللحمه,فطير باللحم,meat feteer|100|480|بيت||منخفض",
    "فطير بالعسل|قطعة|450|فطير بالعسل الاسود,فطير بالعسل,feteer with honey,honey pastry|100|450|بيت||منخفض",
    "حواوشي|ساندوتش|450|حواوشى,لحمة بعيش,~hawawshi,meat stuffed bread|200|225|بيت||منخفض",
    "كبدة إسكندراني|طبق|350|كبده,كبده اسكندراني,كبدة,alexandrian liver,liver|250|140|بيت||منخفض",
    "كبدة مشوية|طبق|350|كبده مشويه,grilled liver,liver|200|175|USDA FDC|168627|عالي",
    "كبدة بالردة|طبق|254|كبده بالرده,liver with bran|200|127|بيت||منخفض",
    "سجق|طبق|400|سجق اسكندراني,سوسيس,سجق,sausage,beef sausage|200|200|بيت||منخفض",
    "سجق بالطماطم|طبق|358|سجق بالصلصه,سجق بالطماطم,sausage in tomato sauce|250|143|بيت||منخفض",
    "ممبار|قطعة|250|ممبارة,ممبار,~mombar,stuffed intestine|120|208|بيت||منخفض",
    "فتة باللحمة|طبق|600|فته,فتة,فتة باللحم,meat fattah,fattah|350|171|بيت||منخفض",
    "فتة بالفراخ|طبق|550|فتة فراخ,فتة بالدجاج,chicken fattah|350|157|بيت||منخفض",
    "رقاق باللحمة|قطعة|450|رقاق,رقاق باللحمه,رقاق باللحم,meat reqaq,meat pie|250|180|بيت||منخفض",
    "رقاق بالبشاميل|قطعة|480|رقاق بالبشاميل,bechamel reqaq|250|192|بيت||منخفض",
    "عجة بالخضار|طبق|220|عجة خضار,عجة بالخضار,vegetable omelette|200|110|بيت||منخفض",
    "فراخ مشوية|صدر|330|فراخ,دجاج,فراخ مشويه,صدور فراخ,فراخ مشوي,فرخة,فرخ,نص فرخة,دجاج مشوي,grilled chicken,chicken,roast chicken|200|165|USDA FDC|171477|عالي",
    "فراخ مقلية|قطعة|224|فراخ مقليه,فراخ بانيه,دجاج مقلي,fried chicken|120|187|USDA FDC|171078|عالي",
    "بروست|ربع|500|بروستد,فراخ بروست,كنتاكي,بروست,broasted chicken,~broast|250|200|بيت||منخفض",
    "فرايد تشيكن|قطعة|280|فرايد دجاج,دجاج مقلي,fried chicken|120|233|بيت||منخفض",
    "ناجتس|قطعة|50|تشيكن ناجتس,ناجتس,chicken nuggets,nuggets|20|250|بيت||منخفض",
    "وراك فراخ|قطعة|280|وراك,ورك فراخ,فخدة فراخ,وراك دجاج,chicken thigh,chicken leg|180|156|بيت||منخفض",
    "شيش طاووق|سيخ|220|شيش,شيش طاووق مشوي,شيش طاووق,shish tawook,chicken skewer|90|244|بيت||منخفض",
    "لحمة مشوية|قطعة|406|لحمه,لحم,لحمه مشويه,كندوز,ستيك,لحم مشوي,grilled meat,beef,steak|200|203|USDA FDC|170208|عالي",
    "كفتة|سيخ|130|كفته,كفته مشويه,كفته مشوي,kofta,minced meat|80|162|بيت||منخفض",
    "كفتة بالطماطم|طبق|350|كفته بالطماطم,كفته بالصلصه,kofta in tomato sauce|250|140|بيت||منخفض",
    "كفتة بالطحينة|طبق|400|كفته بالطحينه,kofta with tahini|250|160|بيت||منخفض",
    "كباب|سيخ|300|كباب مشوي,كباب حلواني,كباب,kebab,kabob|90|333|بيت||منخفض",
    "حمام محشي|حبة|600|حمام,حمام محشي,stuffed pigeon,pigeon|300|200|بيت||منخفض",
    "حمام مشوي|حبة|400|حمام مشوى,grilled pigeon,pigeon|250|160|بيت||منخفض",
    "سمان مشوي|حبة|200|سمان,سمان مشوي,grilled quail,quail|120|167|بيت||منخفض",
    "بطة|ربع|550|بطه,بطة مشوية,بط,duck,roast duck|250|220|بيت||منخفض",
    "كوارع|طبق|500|كوارع مشوية,كوارع,~kawaree,trotters|300|167|بيت||منخفض",
    "كوارع بالحمص|طبق|520|كوارع بالحمص,trotters with chickpeas|350|149|بيت||منخفض",
    "لحمة بالبصل|طبق|375|لحمه بالبصل,لحمه بصلصة,لحم بالبصل,meat with onions|250|150|بيت||منخفض",
    "بانيه|قطعة|256|بانيه مقلي,اسكالوب,بانيه,schnitzel,breaded cutlet|120|213|بيت||منخفض",
    "برجر لحم|ساندوتش|550|برجر,هامبرجر,برجر لحم,beef burger,hamburger|220|250|USDA FDC|174032|عالي",
    "برجر فراخ|ساندوتش|450|تشيكن برجر,برجر دجاج,chicken burger|200|225|بيت||منخفض",
    "هوت دوج|ساندوتش|320|هوتدوج,هوت دوج,hot dog|120|267|بيت||منخفض",
    "شاورما فراخ|ساندوتش|450|شاورما,شاورمة,شاورما دجاج,chicken shawarma,shawarma|220|205|بيت||منخفض",
    "شاورما لحمة|ساندوتش|520|شاورما لحمه,شاورما لحم,meat shawarma,beef shawarma|220|236|بيت||منخفض",
    "شاورما صحن|طبق|458|شاورما دجاج صحن,شاورما صحن,shawarma plate|250|183|بيت||منخفض",
    "كبسة|طبق|600|كبسه,كبسة فراخ,كبسة لحم,kabsa,spiced rice with meat|400|150|بيت||منخفض",
    "سمك بلطي|قطعة|240|سمك,بلطي,سمك بلطي,tilapia,fish|250|96|USDA FDC|175176|عالي",
    "سمك بوري|قطعة|280|بوري,سمك بوري,mullet,fish|250|112|بيت||منخفض",
    "سمك دنيس|قطعة|250|دنيس,سمك دنيس,sea bream,fish|250|100|بيت||منخفض",
    "فيليه سمك|قطعة|126|فيليه,سمك فيليه,فيليه سمك,fish fillet,fillet|120|105|USDA FDC|171956|عالي",
    "جمبري|طبق|106|جمبري مقلي,روبيان,جمبري,shrimp,prawns|150|71|USDA FDC|174210|عالي",
    "كابوريا|طبق|124|كابوريا مسلوقة,سلطعون,كابوريا,crab|150|83|USDA FDC|174205|عالي",
    "سبط|طبق|180|سبيط,كاليماري,سبط,calamari,squid|200|90|بيت||منخفض",
    "رنجة|قطعة|200|رنجه,رنجة مشوية,سمك رنجه,سمك مملح,smoked herring,herring|100|200|بيت||منخفض",
    "فسيخ|قطعة|233|فسيخ مملح,فسيخ,~fesikh,salted fish|100|233|بيت||منخفض",
    "سردين|طبق|312|سردينه,سردين,sardines|150|208|USDA FDC|175139|عالي",
    "تونة|علبة|69|تونة معلبة,تونة بالزيت,تونة,tuna,canned tuna|80|86|USDA FDC|173709|عالي",
    "سلطة تونة|طبق|280|سلطة تونه,tuna salad|250|112|بيت||منخفض",
    "ملوخية|طبق|125|ملوخيه,ملوخيه بالفراخ,molokhia,jute mallow stew|250|50|بيت||منخفض",
    "ملوخية باللحمة|طبق|280|ملوخيه باللحمه,ملوخية باللحم,molokhia with meat|320|88|بيت||منخفض",
    "بامية|طبق|55|باميه,okra,bamia|250|22|USDA FDC|169261|عالي",
    "بامية باللحمة|طبق|320|باميه باللحمه,بامية باللحم,okra with meat|320|100|بيت||منخفض",
    "بامية بالبشاميل|طبق|400|بامية بالبشاميل,okra with bechamel|300|133|بيت||منخفض",
    "مسقعة|طبق|208|مسقعه,باذنجان,moussaka,eggplant|250|83|بيت||منخفض",
    "باذنجان مقلي|طبق|210|بتنجان مقلي,باذنجان مقلي,fried eggplant,fried aubergine|150|140|بيت||منخفض",
    "باذنجان بالبشاميل|طبق|450|باذنجان بالبشاميل,eggplant bechamel|300|150|بيت||منخفض",
    "سبانخ|طبق|58|سبانخ,spinach|250|23|USDA FDC|168463|عالي",
    "كوسة|طبق|38|كوسه,كوسا,zucchini,courgette|250|15|USDA FDC|169292|عالي",
    "كوسة باللحمة|طبق|300|كوسه باللحمه,كوسا باللحم,zucchini with meat|320|94|بيت||منخفض",
    "كوسة بالطماطم|طبق|132|كوسه بالطماطم,كوسا بالطماطم,zucchini with tomato|250|53|بيت||منخفض",
    "كوسة بالبشاميل|طبق|420|كوسه بالبشاميل,كوسا بالبشاميل,zucchini bechamel|300|140|بيت||منخفض",
    "كوسة مقلية|طبق|165|كوسه مقليه,كوسا مقلية,fried zucchini|150|110|بيت||منخفض",
    "فاصوليا|طبق|88|فاصوليا بيضا,فاصوليا,white beans,beans|250|35|USDA FDC|169141|عالي",
    "فاصوليا باللحمة|طبق|350|فاصوليا باللحمه,فاصوليا باللحم,white beans with meat|320|109|بيت||منخفض",
    "لوبيا|طبق|290|لوبيا بالصلصة,لوبيا,black eyed peas,cowpeas|250|116|USDA FDC|173759|عالي",
    "بسلة|طبق|210|بسله,peas,green peas|250|84|USDA FDC|170420|عالي",
    "بسلة بالجزر|طبق|150|بسله بالجزر,peas with carrots|250|60|بيت||منخفض",
    "شكشوكة|طبق|180|شكشوكه,shakshuka|250|72|بيت||منخفض",
    "شكشوكة بالجبنة|طبق|240|شكشوكة بالجبنه,شكشوكة بالجبن,shakshuka with cheese|280|86|بيت||منخفض",
    "شكشوكة بالبسطرمة|طبق|260|شكشوكة بالبسطرمة,shakshuka with pastirma|280|93|بيت||منخفض",
    "صينية بطاطس|طبق|318|بطاطس بالفرن,صينية بطاطس,baked potato tray,roast potatoes|250|127|بيت||منخفض",
    "طاجن بطاطس باللحمة|طبق|480|طاجن بطاطس,طاجن بطاطس باللحم,potato and meat tagine|350|137|بيت||منخفض",
    "بطاطس مقلية|طبق|222|بطاطس,بطاطا مقليه,بطاطس محمرة,بطاطس مقلية,french fries,fries,fried potatoes,batates ma2leya,ma2leya,batates ma2lya|150|148|USDA FDC|168445|عالي",
    "بطاطس مسلوقة|حبة|129|بطاطس مسلوقه,بطاطا مسلوقه,boiled potato,potato|150|86|USDA FDC|170440|عالي",
    "بطاطا حلوة|حبة|180|بطاطا,بطاطا مشوية,بطاطا حلوة,sweet potato|200|90|USDA FDC|168483|عالي",
    "بطاطس بالجبنة|طبق|350|بطاطس بالجبنه,بطاطس بالجبن,potato with cheese|250|140|بيت||منخفض",
    "بطاطس باللحمة|طبق|450|بطاطس باللحمه,بطاطس باللحم,potato with meat|350|129|بيت||منخفض",
    "محشي ورق عنب|قطعة|50|محشي,ورق عنب,محشي ورق عنب,stuffed grape leaves,vine leaves|40|125|بيت||منخفض",
    "ورق عنب بالزيت|طبق|260|ورق عنب بالزيت,grape leaves in oil|250|104|بيت||منخفض",
    "ورق عنب باللحمة|طبق|350|ورق عنب باللحمه,ورق عنب باللحم,grape leaves with meat|250|140|بيت||منخفض",
    "محشي كرنب|قطعة|45|كرنب محشي,محشي كرنب,stuffed cabbage|80|56|بيت||منخفض",
    "ملفوف محشي|قطعة|45|كرنب,ملفوف محشي,stuffed cabbage|80|56|بيت||منخفض",
    "محشي كوسة|قطعة|55|محشي كوسه,محشي كوسا,stuffed zucchini|80|69|بيت||منخفض",
    "محشي فلفل|قطعة|60|فلفل محشي,stuffed peppers|90|67|بيت||منخفض",
    "طماطم محشي|قطعة|55|طماطم محشي,stuffed tomatoes|90|61|بيت||منخفض",
    "مكرونة بالبشاميل|طبق|600|مكرونه بشاميل,بشاميل,مكرونة بشاميل,معكرونة بالبشاميل,pasta bechamel,macaroni bechamel|350|171|بيت||منخفض",
    "مكرونة بالبشاميل باللحمة|طبق|680|بشاميل باللحمة,معكرونة بالبشاميل باللحم,bechamel pasta with meat|380|179|بيت||منخفض",
    "مكرونة مسلوقة|كوب|316|مكرونه,معكرونه,مكرونه مسلوقه,معكرونة مسلوقة,boiled pasta,pasta,macaroni|200|158|USDA FDC|168928|عالي",
    "مكرونة بالصلصة|طبق|320|مكرونه بالصلصه,مكرونة بصلصة,معكرونة بالصلصة,pasta with tomato sauce|300|107|بيت||منخفض",
    "مكرونة باللحمة|طبق|520|مكرونه باللحمه,معكرونة باللحم,pasta with meat|350|149|بيت||منخفض",
    "مكرونة بالجبنة|طبق|450|مكرونه بالجبنه,معكرونة بالجبن,pasta with cheese,macaroni and cheese|300|150|بيت||منخفض",
    "صينية مكرونة بالفرن|طبق|500|مكرونة بالفرن,صينية مكرونة,صينية معكرونة بالفرن,baked pasta,pasta bake|350|143|بيت||منخفض",
    "شوربة عدس|طبق|180|شوربه عدس,عدس شوربه,lentil soup|300|60|بيت||منخفض",
    "عدس بجبة|طبق|290|عدس,عدس بجبه,lentils,brown lentils|250|116|USDA FDC|172421|عالي",
    "شوربة فراخ|طبق|150|شوربه فراخ,شوربة دجاج,chicken soup|300|50|بيت||منخفض",
    "شوربة خضار|طبق|110|شوربه خضار,vegetable soup|300|37|بيت||منخفض",
    "شوربة كوارع|طبق|250|شوربة كوارع,trotter soup|300|83|بيت||منخفض",
    "لسان عصفور|طبق|332|لسان العصفور,orzo,small pasta|250|133|بيت||منخفض",
    "رز أبيض|كوب|260|رز,ارز,رز ابيض,ارز ابيض,رز مسلوق,white rice,rice|200|130|USDA FDC|168935|عالي",
    "رز بالشعرية|كوب|230|رز بالشعريه,ارز بالشعريه,rice with vermicelli|220|105|بيت||منخفض",
    "رز بالخلطة|طبق|318|رز بالخلطه,أرز بالخلطة,spiced rice,rice with nuts|250|127|بيت||منخفض",
    "رز صيادية|طبق|480|رز صياديه,أرز صيادية,ارز صياديه,صيادية,صياديه,sayadieh rice,rice with tomato sauce|300|160|بيت||منخفض",
    "رز معمر|طبق|520|أرز معمر,baked rice with milk,rice casserole|350|149|بيت||منخفض",
    "كشري|طبق|550|كشرى,كشري بالصوص,كشري مصري,koshari,koshary|350|157|بيت||منخفض",
    "كشري باللحمة|طبق|700|كشري باللحم,koshari with meat|450|156|بيت||منخفض",
    "سلطة بلدي|طبق|60|سلطه,سلطه بلدي,خضار,سلطة,salad,green salad|150|40|بيت||منخفض",
    "سلطة خضراء|طبق|45|سلطه خضراء,خس,جرجير,green salad,lettuce|120|38|بيت||منخفض",
    "سلطة جرجير|طبق|90|جرجير,سلطة جرجير,arugula salad,rocket salad|120|75|بيت||منخفض",
    "سلطة كول سلو|طبق|180|كول سلو,coleslaw|150|120|بيت||منخفض",
    "بابا غنوج|طبق|120|بابا غنوج بالطحينة,بابا غنوج,baba ghanoush,eggplant dip|100|120|بيت||منخفض",
    "طحينة|حصة|178|طحينه,صوص طحينة,tahini,tahini sauce|30|592|USDA FDC|168604|عالي",
    "حمص بالطحينة|طبق|188|حمص,حمص بالطحينه,حمص الشام,hummus|150|125|بيت||منخفض",
    "حمص مسلوق|طبق|246|حمص مسلوق,boiled chickpeas,chickpeas|150|164|USDA FDC|173757|عالي",
    "قرنبيط مقلي|طبق|165|قرنبيط,قرنبيط مقلي,زهرة مقلية,fried cauliflower,cauliflower|150|110|بيت||منخفض",
    "خضار سوتيه|طبق|112|خضار سوتيه,sauteed vegetables,mixed vegetables|150|75|بيت||منخفض",
    "فول أخضر|طبق|93|فول أخضر,green fava beans,broad beans|150|62|USDA FDC|170378|عالي",
    "فول بالطحينة|طبق|280|فول بالطحينه,fava beans with tahini|280|100|بيت||منخفض",
    "فول بالزيت الحار|طبق|250|فول بالزيت الحار,fava beans in chili oil|250|100|بيت||منخفض",
    "مقليات مشكلة|طبق|262|مقليات,مقليات مشكلة,mixed fried vegetables|150|175|بيت||منخفض",
    "كبيبة|قطعة|120|كبة,kibbeh|60|200|بيت||منخفض",
    "ساندوتش فول|ساندوتش|280|فول بعيش,ساندوتش فول,fava bean sandwich,bean sandwich|200|140|بيت||منخفض",
    "ساندوتش طعمية|ساندوتش|300|ساندوتش طعميه,فلافل ساندوتش,ساندوتش فلافل,falafel sandwich|200|150|بيت||منخفض",
    "ساندوتش كبدة|ساندوتش|350|ساندوتش كبده,كبده ساندوتش,liver sandwich|200|175|بيت||منخفض",
    "ساندوتش سجق|ساندوتش|380|ساندوتش سجق,sausage sandwich|200|190|بيت||منخفض",
    "ساندوتش جبنة|ساندوتش|220|ساندوتش جبنه,جبنه بعيش,ساندوتش جبن,cheese sandwich|150|147|بيت||منخفض",
    "ساندوتش تونة|ساندوتش|300|ساندوتش تونه,tuna sandwich|180|167|بيت||منخفض",
    "ساندوتش كفتة|ساندوتش|400|ساندوتش كفته,kofta sandwich|200|200|بيت||منخفض",
    "ساندوتش كباب|ساندوتش|420|ساندوتش كباب,kebab sandwich|200|210|بيت||منخفض",
    "ساندوتش رومي|ساندوتش|280|ساندوتش رومي,romano cheese sandwich|150|187|بيت||منخفض",
    "بيتزا|قطعة|285|بيتزا فراخ,بيتزا,pizza|120|238|بيت||منخفض",
    "بيتزا مارجريتا|قطعة|250|بيتزا مارجريتا,margherita pizza|120|208|بيت||منخفض",
    "بيتزا خضار|قطعة|240|بيتزا خضار,vegetable pizza|120|200|بيت||منخفض",
    "اندومي|كيس|380|اندومى,اندومي بالجبنة,instant noodles|75|507|بيت||منخفض",
    "نودلز|طبق|400|نودلز صيني,نودلز,noodles,chinese noodles|350|114|بيت||منخفض",
    "شيبسي|كيس|266|شيبس,بطاطس شيبسي,شيبسي,chips,potato chips,crisps|50|532|USDA FDC|169677|عالي",
    "شيبسي بالجبنة|كيس|170|شيبسي بالجبنه,شيبسي بالجبن,cheese chips|50|340|بيت||منخفض",
    "فشار|كيس|116|فشار بالزيت,فشار,popcorn|30|387|USDA FDC|167959|عالي",
    "سوشي|قطعة|50|سوشي,sushi|30|167|بيت||منخفض",
    "كنافة|قطعة|350|كنافه,kunafa,knafeh|120|292|بيت||منخفض",
    "كنافة بالكريمة|قطعة|420|كنافه بالكريمه,kunafa with cream|100|420|بيت||منخفض",
    "بسبوسة|قطعة|280|بسبوسه,basbousa,semolina cake|100|280|بيت||منخفض",
    "بقلاوة|قطعة|250|بقلاوه,baklava|80|312|بيت||منخفض",
    "أم علي|طبق|450|ام علي,om ali,bread pudding|250|180|بيت||منخفض",
    "رز بلبن|طبق|280|رز باللبن,أرز باللبن,أرز بلبن,rice pudding,r2z b2lbny,roz bel laban,rice bel laban|200|140|بيت||منخفض",
    "مهلبية|طبق|200|مهلبيه,muhallebi,milk pudding|150|133|بيت||منخفض",
    "كريم كراميل|طبق|230|كراميل,كريم كراميل,creme caramel,flan|120|192|بيت||منخفض",
    "قطايف|قطعة|180|قطايف بالجبنة,قطايف,qatayef,stuffed pancakes|60|300|بيت||منخفض",
    "زلابية|قطعة|150|زلابيه,~zalabia,doughnut|40|375|بيت||منخفض",
    "لقمة القاضي|قطعة|80|لقمه القاضي,عوامة,~luqaimat,dumplings in syrup|25|320|بيت||منخفض",
    "حلاوة طحينية|حصة|180|حلاوه طحينيه,halva,halawa|30|600|بيت||منخفض",
    "شوكولاتة|قطعة|179|شوكولاته,شيكولاته,شكولاته,chocolate|30|598|USDA FDC|170273|عالي",
    "شوكولاتة بالحليب|قطعة|90|شوكولاته باللبن,شوكولاتة بالحليب,milk chocolate|100|90|بيت||منخفض",
    "بسكويت|قطعة|60|بسكوت,بسكويت,biscuit,cookie|15|400|بيت||منخفض",
    "بسكويت شاي|قطعة|40|بسكويت شاي,tea biscuit,shortbread|12|333|بيت||منخفض",
    "كيك|قطعة|280|كيكة,تورتة,كيك,جاتوه,جاتو,حته جاتوه,cake,sponge cake|100|280|بيت||منخفض",
    "بصل|بصلة|40|بصل مصري,بصلة,بصل ابيض,onion,white onion|100|40|بيت||منخفض",
    "حلويات مشكلة|طبق|380|حلويات,حلويات مشكله,حلو,حلوى,سويتس,sweets,assorted sweets,dessert|100|380|بيت||منخفض",
    "ديبسابيتو|قطعة|230|ديبسابيتو,دبسابيتو,ديبس بيتو,dibsabito,deep sabbito|60|383|بيت||منخفض",
    "براوني|قطعة|230|براوني,براونى,brownie,brownies|60|383|بيت||منخفض",
    "نوتيلا|ملعقة|81|نوتيلا,نوتيلا بالبندق,nutella,chocolate spread|15|539|بيت||منخفض",
    "وافل|قطعة|218|وافل,waffle,waffles|75|291|بيت||منخفض",
    "كرواسون|قطعة|244|كرواسون,croissant|60|406|بيت||منخفض",
    "فطائر|قطعة|232|فطاير,فطيرة,فطائر بالجبنة,pastry,pie|80|290|بيت||منخفض",
    "كورن فليكس|كوب|107|كورن فليكس,كورنفليكس,corn flakes,cereal|30|357|بيت||منخفض",
    "شوفان|كوب|156|شوفان,شوفان باللبن,oats,oatmeal|40|389|بيت||منخفض",
    "بليلة|طبق|240|بليله,بليلة باللبن,belila,wheat porridge|200|120|بيت||منخفض",
    "لانشون|شريحة|50|لانشون,لانشون فراخ,لانشون لحمة,luncheon meat,cold cuts|20|250|بيت||منخفض",
    "دوناتس|قطعة|280|دونات,دوناتس,donut,doughnut|80|350|بيت||منخفض",
    "آيس كريم|كوب|207|ايس كريم,ايسكريم,مثلجات,ice cream|100|207|USDA FDC|167575|عالي",
    "كاسترد|طبق|200|كاسترد,custard|150|133|بيت||منخفض",
    "فطيرة تفاح|قطعة|300|ابل باي,فطيرة تفاح,apple pie|120|250|بيت||منخفض",
    "جيلي|طبق|120|جيلي,jelly,jello|120|100|بيت||منخفض",
    "عسل|ملعقة|64|عسل نحل,عسل,honey|21|304|USDA FDC|169640|عالي",
    "مربى|ملعقة|56|مربى فراولة,مربى,jam,strawberry jam|20|278|USDA FDC|169641|عالي",
    "فشار بالكراميل|كيس|180|فشار كراميل,فشار بالكراميل,caramel popcorn|30|600|بيت||منخفض",
    "مكسرات بالعسل|حصة|220|مكسرات بالعسل,honey nuts|30|733|بيت||منخفض",
    "شاي|كوب|2|شاي سادة,شاى,tea|200|1|بيت||منخفض",
    "شاي بلبن|كوب|60|شاي بلبن,شاي باللبن,شاي لبن,شايب بلبن,شاي ب لبن,شاي حليب,شاي بالحليب,tea with milk,milk tea|220|27|بيت||منخفض",
    "شاي بالسكر|كوب|40|شاي بسكر,شاي مسكر,شاي بالسكر,sweet tea,tea with sugar|200|20|بيت||منخفض",
    "شاي أخضر|كوب|2|شاي اخضر,green tea|200|1|بيت||منخفض",
    "ينسون|كوب|5|شاي ينسون,ينسون,anise tea,anise|200|2|بيت||منخفض",
    "حلبة|كوب|20|حلبه,fenugreek,fenugreek tea|200|10|بيت||منخفض",
    "قهوة|كوب|2|قهوه,قهوه سادة,coffee|150|1|USDA FDC|171890|عالي",
    "قهوة تركية|فنجان|30|قهوه تركي,تركي,قهوة تركية,turkish coffee|60|50|بيت||منخفض",
    "اسبريسو|فنجان|5|اسبرسو,اسبريسو,espresso|30|17|بيت||منخفض",
    "قهوة باللبن|كوب|120|لاتيه,كابتشينو,قهوة بالحليب,latte,cappuccino,coffee with milk|220|55|بيت||منخفض",
    "نسكافيه|كوب|90|كافيه,نسكافيه باللبن,نسكافيه,instant coffee,nescafe|200|45|بيت||منخفض",
    "قرفة|كوب|40|قرفه,قرفة باللبن,cinnamon tea,cinnamon|200|20|بيت||منخفض",
    "كركديه|كوب|5|كركدي,كركديه,hibiscus tea,~karkade|200|2|بيت||منخفض",
    "عرقسوس|كوب|10|عرق سوس,عرقسوس,licorice tea,~erk sous|200|5|بيت||منخفض",
    "تمر هندي|كوب|90|تمر هندى,tamarind drink,tamarind|200|45|بيت||منخفض",
    "سوبيا|كوب|120|سوبيا باللبن,سوبيا,~sobia|240|50|بيت||منخفض",
    "سحلب|كوب|180|سحلب بالمكسرات,سحلب,sahlab,sahlab drink|250|72|بيت||منخفض",
    "عصير مانجا|كوب|150|عصير مانجه,مانجا عصير,عصير مانجو,mango juice,mango|240|62|بيت||منخفض",
    "عصير برتقال|كوب|108|برتقال عصير,عصير برتقال,orange juice|240|45|USDA FDC|169098|عالي",
    "عصير جوافة|كوب|120|عصير جوافه,جوافة عصير,guava juice,guava|240|50|بيت||منخفض",
    "عصير ليمون|كوب|80|ليمون عصير,ليموناضة,عصير ليمون,lemonade,lemon juice|240|33|بيت||منخفض",
    "عصير فراولة|كوب|130|فراولة عصير,عصير فراولة,strawberry juice,strawberry|240|54|بيت||منخفض",
    "عصير موز باللبن|كوب|200|عصير موز,موز باللبن,عصير موز بالحليب,banana milkshake,banana milk|250|80|بيت||منخفض",
    "عصير قصب|كوب|180|قصب,قصب سكر,عصير قصب,sugarcane juice|240|75|بيت||منخفض",
    "عصير تفاح|كوب|110|عصير تفاح,apple juice|240|46|بيت||منخفض",
    "عصير خضار|كوب|80|عصير جزر,عصير خضار,vegetable juice,carrot juice|240|33|بيت||منخفض",
    "كولا|علبة|135|كوكاكولا,بيبسي,كوكا,كولا,cola,coke,pepsi|330|41|USDA FDC|174851|عالي",
    "سبرايت|علبة|135|سفن اب,سفن أب,7up,سبرايت,sprite,lemonade soda|330|41|USDA FDC|173205|عالي",
    "فيروز|علبة|130|فيروز,~fayrouz,apple soda|330|39|بيت||منخفض",
    "ريد بول|علبة|110|ريدبول,مشروب طاقة,ريد بول,red bull,energy drink|250|44|بيت||منخفض",
    "مياه|كوب|0|ماء,ميه,مياه معدنية,water,mineral water|240|0|USDA FDC|173647|عالي",
    "لبن|كوب|146|حليب,لبن كامل الدسم,milk,whole milk|240|61|USDA FDC|171265|عالي",
    "لبن خالي الدسم|كوب|82|حليب قليل الدسم,حليب خالي الدسم,skim milk,low fat milk|240|34|USDA FDC|171269|عالي",
    "زبادي|علبة|104|روب,يوغرت,زبادى,yogurt,yoghurt|170|61|USDA FDC|171284|عالي",
    "زبادي بالعسل|علبة|140|زبادي بعسل,زبادي بالعسل,yogurt with honey|200|70|بيت||منخفض",
    "رايب|كوب|110|لبن رايب,رايب,~rayeb,buttermilk|240|46|بيت||منخفض",
    "حليب بالشوكولاتة|كوب|208|لبن بالشوكولاتة,كاكاو,حليب بالشوكولاتة,chocolate milk,cocoa|250|83|USDA FDC|170879|عالي",
    "ميلك شيك|كوب|350|ميلكشيك,ميلك شيك,milkshake|300|117|بيت||منخفض",
    "لبن بالتمر|كوب|230|حليب بالتمر,dates with milk,date milk|200|115|بيت||منخفض",
    "موزة|حبة|107|موز,موزه,banana|120|89|USDA FDC|173944|عالي",
    "تفاحة|حبة|103|تفاح,تفاحه,apple|180|57|USDA FDC|168203|عالي",
    "برتقالة|حبة|66|برتقال,برتقاله,orange|140|47|USDA FDC|169097|عالي",
    "يوسفي|حبة|48|مندرين,كلمنتينا,يوسفي,mandarin,clementine|90|53|USDA FDC|169105|عالي",
    "بطيخ|شريحة|75|رقي,بطيخ,watermelon|250|30|USDA FDC|167765|عالي",
    "شمام|شريحة|68|كانتلوب,شمام,melon,cantaloupe|200|34|USDA FDC|169092|عالي",
    "عنب|حصة|104|عنب,grapes|150|69|USDA FDC|174683|عالي",
    "مانجا|حبة|200|مانجه,مانجة,مانجو,mango|200|100|بيت||منخفض",
    "فراولة|حصة|48|فراوله,strawberry|150|32|USDA FDC|167762|عالي",
    "جوافة|حبة|68|جوافه,guava|100|68|USDA FDC|173044|عالي",
    "رمان|حبة|124|رمان,pomegranate|150|83|USDA FDC|169134|عالي",
    "تين|حبة|44|تين,fig|60|74|USDA FDC|173021|عالي",
    "تين شوكي|حبة|40|صبار,تين شوكي,prickly pear,cactus fruit|100|40|بيت||منخفض",
    "خوخ|حبة|31|خوخة,خوخ,peach|80|39|USDA FDC|169928|عالي",
    "مشمش|حبة|19|مشمشة,مشمش,apricot|40|48|USDA FDC|171697|عالي",
    "كمثرى|حبة|97|كمثري,إجاص,pear|170|57|USDA FDC|169118|عالي",
    "أناناس|شريحة|36|اناناس,pineapple|80|45|USDA FDC|168193|عالي",
    "كيوي|حبة|49|كيوي,kiwi|80|61|USDA FDC|168153|عالي",
    "أفوكادو|حبة|240|افوكادو,avocado|150|160|USDA FDC|171705|عالي",
    "ليمون|حبة|17|ليمونه,ليمون,lemon|60|29|USDA FDC|167746|عالي",
    "بلح|حبة|28|تمر,بلح,dates,date|10|277|USDA FDC|168191|عالي",
    "لوز|حصة|174|لوز,almonds|30|579|USDA FDC|170567|عالي",
    "كاجو|حصة|166|كاجو,cashew,cashews|30|553|USDA FDC|170162|عالي",
    "فستق|حصة|168|فستق,pistachio,pistachios|30|560|USDA FDC|170184|عالي",
    "بندق|حصة|188|بندق,hazelnut,hazelnuts|30|628|USDA FDC|170581|عالي",
    "بزر|حصة|168|بزر لب,بزر,pumpkin seeds,seeds|30|559|USDA FDC|170556|عالي",
    "لب|حصة|167|لب سوري,لب,sunflower seeds,seeds|30|557|USDA FDC|169407|عالي",
    "فول سوداني|حصة|176|سوداني,فول سوداني,peanut,peanuts|30|587|USDA FDC|173806|عالي",
    "فول سوداني مملح|حصة|180|فول سوداني مملح,salted peanuts|30|600|بيت||منخفض",
    "مكسرات|حصة|180|مكسرات,nuts,mixed nuts|30|600|بيت||منخفض",
    "مكسرات مشكلة|حصة|200|مكسرات مشكله,mixed nuts|30|667|بيت||منخفض",
    "كراكرز|كيس|130|كراكير,كراكرز,crackers|30|433|بيت||منخفض",
    "بروتين بار|قطعة|200|بروتين,بروتين بار,protein bar|60|333|بيت||منخفض",
    "فراخ مسلوقة|صدر|302|فراخ مسلوقه,فرخة مسلوقة,فراخ مطبوخة,دجاج مسلوق,boiled chicken|200|151|USDA FDC|171478|عالي",
    "فراخ بانيه|قطعة|240|بانيه,فراخ بانيه,فراخ بالبقسماط,دجاج بانيه,breaded chicken,chicken cutlet|120|200|بيت||منخفض",
    "سمك مشوي|قطعة|158|سمك مشوي,فيليه مشوي,سمك على الفحم,grilled fish|150|105|USDA FDC|171956|عالي",
    "سمك مقلي|قطعة|200|سمك مقلي,سمك محمر,سمك بالبقسماط,fried fish|120|167|بيت||منخفض",
    "لحمة مسلوقة|طبق|453|لحمة مسلوقه,لحمة مطبوخة,سلق لحمة,لحم مسلوق,boiled beef,boiled meat|150|302|USDA FDC|168667|عالي",
    "بطاطس بالفرن|طبق|186|بطاطس بالفرن,بطاطس مشوية,بطاطس مطبوخة,baked potato,roast potato|200|93|USDA FDC|170093|عالي",
    "رز أبيض بالزيت|طبق|368|رز بالزيت,رز مع زيت,أرز بالزيت,rice with oil|200|184|بيت||منخفض",
    "مكرونة مسلوقة بالزيت|طبق|424|مكرونة بالزيت,معكرونة بالزيت,pasta with oil|200|212|بيت||منخفض",
    "بطاطس مسلوقة بالزيت|طبق|280|بطاطس بالزيت,potato with oil|200|140|بيت||منخفض",
    "كوسة بالزيت|طبق|138|كوسة مقلية بالزيت,كوسا بالزيت,zucchini with oil|200|69|بيت||منخفض",
  ];
}
```

```fn
function row(line: string): map {
  let f = split(line, "|");
  let m = {};
  m = put(m, "n", str(at(f, 0)));
  m = put(m, "u", str(at(f, 1)));
  m = put(m, "k", int_or(str(at(f, 2)), 0));
  m = put(m, "a", str(at(f, 3)));
  m = put(m, "g", int_or(str(at(f, 4)), 150));
  m = put(m, "p100", int_or(str(at(f, 5)), 0));
  m = put(m, "src", str(at(f, 6)));
  m = put(m, "sid", str(at(f, 7)));
  m = put(m, "conf", str(at(f, 8)));
  return m;
}
```

```fn
function digits(s: string): string {
  let t = s;
  t = replace(t, "٠", "0");
  t = replace(t, "١", "1");
  t = replace(t, "٢", "2");
  t = replace(t, "٣", "3");
  t = replace(t, "٤", "4");
  t = replace(t, "٥", "5");
  t = replace(t, "٦", "6");
  t = replace(t, "٧", "7");
  t = replace(t, "٨", "8");
  t = replace(t, "٩", "9");
  t = replace(t, "٫", ".");
  t = replace(t, "٬", "");
  return t;
}
```

```fn
// النقطة والفاصلة بين رقمين فاصلة عشرية مش علامة ترقيم: «٢٠٠٫٦ جرام» كانت
// بتتحول «٢٠٠ ٦» فالجرام يتقرا ٢٠٠، و«٠٫٢ كيلو» كانت تطلع صفر جرام.
function is_digit_char(c: string): boolean {
  if (len(c) != 1) {
    return false;
  }
  for d in ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"] {
    if c == d {
      return true;
    }
  }
  return false;
}
```

```fn
function keep_decimals(s: string): string {
  let cs = chars(s);
  let out = [];
  let i = 0;
  while (i < len(cs)) {
    let c = str(at(cs, i));
    if (c == "." or c == ",") {
      // فاصلة عشرية بس لما يكون فيه رقم على الناحيتين، وإلا مسافة زي الأول.
      let keep = 0;
      if (i > 0 and i + 1 < len(cs)) {
        if (is_digit_char(str(at(cs, i - 1))) and is_digit_char(str(at(cs, i + 1)))) {
          keep = 1;
        }
      }
      if (keep == 1) {
        push(out, ".");
      } else {
        push(out, " ");
      }
    } else {
      push(out, c);
    }
    i = i + 1;
  }
  return join(out, "");
}
```

```fn
function norm(s: string): string {
  let t = keep_decimals(lower(digits(s)));
  t = replace(t, "أ", "ا");
  t = replace(t, "إ", "ا");
  t = replace(t, "آ", "ا");
  t = replace(t, "ى", "ي");
  t = replace(t, "ة", "ه");
  t = replace(t, "ؤ", "و");
  t = replace(t, "ئ", "ي");
  t = replace(t, "ـ", "");
  t = replace(t, "َ", "");
  t = replace(t, "ُ", "");
  t = replace(t, "ِ", "");
  t = replace(t, "ّ", "");
  t = replace(t, "ْ", "");
  t = replace(t, "ً", "");
  t = replace(t, "ٌ", "");
  t = replace(t, "ٍ", "");
  t = replace(t, "ٰ", "");
  t = replace(t, "،", " ");
  t = replace(t, "؟", " ");
  t = replace(t, "!", " ");
  t = replace(t, "?", " ");
  t = replace(t, ":", " ");
  t = replace(t, "+", " ");
  t = replace(t, "-", " ");
  t = replace(t, "  ", " ");
  t = replace(t, "  ", " ");
  t = replace(t, "  ", " ");
  return collapse(t);
}
```

```fn
// «كشرىىى» و«ملوخيهه»: الحرف المكرر جنب نفسه بيتحول لحرف واحد.
function collapse(s: string): string {
  let ar = "ابتثجحخدذرزسشصضطظعغفقكلمنهويء";
  let out = "";
  let prev = "";
  let i = 0;
  while (i < len(s)) {
    let c = substr(s, i, 1);
    let same = c == prev and contains(ar, c);
    if (not same) {
      out = out + c;
    }
    prev = c;
    i = i + 1;
  }
  return out;
}
```

```fn
// الطريقة اللي الناس بتكتب بيها فعلًا، كلمة بكلمة. الكلمة اللي هنا بتتحول
// للعربي الصح قبل المطابقة، بدل ما تتحول حرف حرف (وده اللي كان بيخلي
// «byd» تبقى «بيد» و«2asab» تبقى «ءسب»). العربي مالوش دخل بالجدول ده.
function arabizi_words(): map {
  let m = {};
  m = put(m, "byd", "بيض");
  m = put(m, "beid", "بيض");
  m = put(m, "mslo2", "مسلوق");
  m = put(m, "maslo2", "مسلوق");
  m = put(m, "2etneen", "اتنين");
  m = put(m, "etneen", "اتنين");
  m = put(m, "2etnin", "اتنين");
  m = put(m, "tlat", "تلاتة");
  m = put(m, "kofta", "كفتة");
  m = put(m, "kebda", "كبدة");
  m = put(m, "sando2sh", "ساندوتش");
  m = put(m, "sandawish", "ساندوتش");
  m = put(m, "3aseer", "عصير");
  m = put(m, "3asir", "عصير");
  m = put(m, "2asab", "قصب");
  m = put(m, "3asab", "قصب");
  m = put(m, "mes2a3a", "مسقعة");
  m = put(m, "ms2a3a", "مسقعة");
  m = put(m, "mesa2a3a", "مسقعة");
  m = put(m, "7amam", "حمام");
  m = put(m, "7amam", "حمام");
  m = put(m, "ma7shi", "محشي");
  m = put(m, "m7shi", "محشي");
  m = put(m, "7alib", "حليب");
  m = put(m, "7aleeb", "حليب");
  m = put(m, "laban", "لبن");
  m = put(m, "2ahwa", "قهوة");
  m = put(m, "ahwa", "قهوة");
  m = put(m, "shay", "شاي");
  m = put(m, "shai", "شاي");
  m = put(m, "3esh", "عيش");
  m = put(m, "3eish", "عيش");
  m = put(m, "3aysh", "عيش");
  m = put(m, "baladi", "بلدي");
  m = put(m, "kobayet", "كوباية");
  m = put(m, "kobaya", "كوباية");
  m = put(m, "borto2an", "برتقال");
  m = put(m, "borto2al", "برتقال");
  m = put(m, "manga", "مانجا");
  m = put(m, "koshary", "كشري");
  m = put(m, "koshari", "كشري");
  m = put(m, "roz", "رز");
  m = put(m, "firakh", "فراخ");
  m = put(m, "fra5", "فراخ");
  m = put(m, "batates", "بطاطس");
  m = put(m, "ma2leya", "مقلية");
  m = put(m, "m2leya", "مقلية");
  m = put(m, "ta3meya", "طعمية");
  m = put(m, "t3meya", "طعمية");
  m = put(m, "fool", "فول");
  m = put(m, "gebna", "جبنة");
  m = put(m, "beyda", "بيضا");
  m = put(m, "samak", "سمك");
  m = put(m, "mashwi", "مشوي");
  m = put(m, "basbosa", "بسبوسة");
  m = put(m, "7alawet", "حلاوة");
  m = put(m, "te7iniya", "طحينية");
  m = put(m, "5odar", "خضار");
  m = put(m, "3asal", "عسل");
  m = put(m, "shatta", "شطة");
  m = put(m, "5obz", "خبز");
  m = put(m, "2ahwa torki", "قهوة تركي");
  return m;
}
```

```fn
function latin_letters(): string {
  return "abcdefghijklmnopqrstuvwxyz";
}
```

```fn
function arabizi(w: string): string {
  if (w == "7up" or w == "7 up") {
    return w;
  }
  let has_lat = false;
  let has_dig = false;
  let i = 0;
  while (i < len(w)) {
    let c = substr(w, i, 1);
    if (contains(latin_letters(), c)) {
      has_lat = true;
    }
    if (contains("23456789", c)) {
      has_dig = true;
    }
    i = i + 1;
  }
  if (not has_lat or not has_dig) {
    return w;
  }
  let t = w;
  t = replace(t, "kh", "خ");
  t = replace(t, "sh", "ش");
  t = replace(t, "th", "ث");
  t = replace(t, "ch", "تش");
  t = replace(t, "gh", "غ");
  t = replace(t, "aa", "ا");
  t = replace(t, "ee", "ي");
  t = replace(t, "oo", "و");
  t = replace(t, "ou", "و");
  t = replace(t, "2", "ء");
  t = replace(t, "3", "ع");
  t = replace(t, "4", "ذ");
  t = replace(t, "5", "خ");
  t = replace(t, "6", "ط");
  t = replace(t, "7", "ح");
  t = replace(t, "8", "ق");
  t = replace(t, "9", "ص");
  t = replace(t, "a", "");
  t = replace(t, "e", "");
  t = replace(t, "i", "");
  t = replace(t, "o", "");
  t = replace(t, "u", "");
  t = replace(t, "b", "ب");
  t = replace(t, "t", "ت");
  t = replace(t, "s", "س");
  t = replace(t, "d", "د");
  t = replace(t, "r", "ر");
  t = replace(t, "z", "ز");
  t = replace(t, "f", "ف");
  t = replace(t, "q", "ق");
  t = replace(t, "k", "ك");
  t = replace(t, "l", "ل");
  t = replace(t, "m", "م");
  t = replace(t, "n", "ن");
  t = replace(t, "h", "ه");
  t = replace(t, "w", "و");
  t = replace(t, "y", "ي");
  t = replace(t, "j", "ج");
  t = replace(t, "g", "ج");
  t = replace(t, "p", "ب");
  t = replace(t, "v", "ف");
  t = replace(t, "x", "كس");
  return t;
}
```

```fn
// كلمات لاتيني مش أكل: أفعال الأكل والحشو وأسماء الأواني.
function lat_stop(): list {
  return ["akalt", "aklt", "akltt", "shrebt", "shrbtt", "ftrt", "ftrtt", "tghadit", "t3shyit",
          "ate", "eat", "eats", "had", "have", "has", "i", "a", "an", "of", "with", "and",
          "plus", "some", "the", "my", "was", "were", "for", "at", "in", "on", "just", "only",
          "about", "around", "plate", "plates", "cup", "cups", "piece", "pieces", "bowl", "bowls",
          "spoon", "spoons", "loaf", "loaves", "glass", "glasses", "today", "yesterday",
          "morning", "night", "breakfast", "lunch", "dinner", "snack", "was", "is", "it",
          "half", "one", "two", "three", "four", "five", "kilo", "kilos", "gram", "grams"];
}
```

```fn
// كلمة لاتيني خالص -> عربي (عربيزي). الكلمة اللي فيها حرف عربي بترجع زي ما هي.
function lat_arabizi(w: string): string {
  let has_lat = false;
  let has_ar = false;
  let i = 0;
  while (i < len(w)) {
    let c = substr(w, i, 1);
    if (contains(latin_letters(), c)) {
      has_lat = true;
    }
    if (contains("ابتثجحخدذرزسشصضطظعغفقكلمنهويء", c)) {
      has_ar = true;
    }
    i = i + 1;
  }
  if (not has_lat or has_ar) {
    return w;
  }
  let t = w;
  t = replace(t, "kh", "خ");
  t = replace(t, "sh", "ش");
  t = replace(t, "th", "ث");
  t = replace(t, "ch", "تش");
  t = replace(t, "gh", "غ");
  t = replace(t, "aa", "ا");
  t = replace(t, "ee", "ي");
  t = replace(t, "oo", "و");
  t = replace(t, "ou", "و");
  t = replace(t, "2", "ء");
  t = replace(t, "3", "ع");
  t = replace(t, "4", "ذ");
  t = replace(t, "5", "خ");
  t = replace(t, "6", "ط");
  t = replace(t, "7", "ح");
  t = replace(t, "8", "ق");
  t = replace(t, "9", "ص");
  t = replace(t, "a", "");
  t = replace(t, "e", "");
  t = replace(t, "i", "");
  t = replace(t, "o", "");
  t = replace(t, "u", "");
  t = replace(t, "b", "ب");
  t = replace(t, "t", "ت");
  t = replace(t, "s", "س");
  t = replace(t, "d", "د");
  t = replace(t, "r", "ر");
  t = replace(t, "z", "ز");
  t = replace(t, "f", "ف");
  t = replace(t, "q", "ق");
  t = replace(t, "k", "ك");
  t = replace(t, "l", "ل");
  t = replace(t, "m", "م");
  t = replace(t, "n", "ن");
  t = replace(t, "h", "ه");
  t = replace(t, "w", "و");
  t = replace(t, "y", "ي");
  t = replace(t, "j", "ج");
  t = replace(t, "g", "ج");
  t = replace(t, "p", "ب");
  t = replace(t, "v", "ف");
  t = replace(t, "x", "كس");
  t = replace(t, "c", "ك");
  return t;
}
```

```fn
// الحروف الساكنة بس: بنشيل حروف العلة الطويلة عشان «فراخ» و«firakh» يتقابلوا.
function skeleton(w: string): string {
  let t = w;
  t = replace(t, "ا", "");
  t = replace(t, "و", "");
  t = replace(t, "ي", "");
  t = replace(t, "ه", "");
  t = replace(t, "ء", "");
  return t;
}
```

```fn
// هل الكلمة لاتيني ومش من كلمات الحشو؟
function is_latin_word(w: string): boolean {
  let has_lat = false;
  let has_ar = false;
  let i = 0;
  while (i < len(w)) {
    let c = substr(w, i, 1);
    if (contains(latin_letters(), c)) {
      has_lat = true;
    }
    if (contains("ابتثجحخدذرزسشصضطظعغفقكلمنهويء", c)) {
      has_ar = true;
    }
    i = i + 1;
  }
  if (not has_lat or has_ar) {
    return false;
  }
  for x in lat_stop() {
    if (w == x) {
      return false;
    }
  }
  return true;
}
```

```fn
function canon(w: string): string {
  let m = arabizi_words();
  if (has(m, w)) {
    return norm(str(get(m, w)));
  }
  let f = fused_words();
  if (has(f, w)) {
    return norm(str(get(f, w)));
  }
  return arabizi(w);
}
```

```fn
// كلمات ملزوقة: «رزوفراخ» أكلة ورا أكلة من غير فعل يفصلهم.
function fused_words(): map {
  let m = {};
  m = put(m, "رزوفراخ", "رز فراخ");
  m = put(m, "رزوفول", "رز فول");
  m = put(m, "رزولحمة", "رز لحمة");
  m = put(m, "فولوطعمية", "فول طعمية");
  m = put(m, "كشريوفول", "كشري فول");
  return m;
}
```

```fn
// «اكلتكشرى»: الفعل ملزوق في اسم الأكلة. بنفصلهم قبل المطابقة.
function unfuse(w: string): string {
  for v in ["اكلت", "شربت", "فطرت", "اتغديت", "اتعشيت", "اخدت"] {
    if (starts_with(w, v) and len(w) > len(v) + 2) {
      return substr(w, len(v), len(w) - len(v));
    }
  }
  return w;
}
```

```fn
function tokens(s: string): list {
  let n = norm(s);
  if (len(n) == 0) {
    return [];
  }
  let out = [];
  for w in split(n, " ") {
    if (len(w) > 0) {
      let c = canon(unfuse(w));
      for part in split(c, " ") {
        // حروف الجر والوصل لوحدها مش جزء من اسم الأكلة، عربي أو لاتيني:
        // «شاي ب لبن» و«shay b laban» لازم يبقوا نفس التوكنز.
        if (len(part) > 0 and part != "ب" and part != "و" and part != "b" and part != "w") {
          push(out, part);
        }
      }
    }
  }
  return out;
}
```

```fn
function strip_al(w: string): string {
  let s = w;
  // «السن» أربع حروف: شرط الطول القديم (أكبر من ٤) كان بيسيب «ال»
  // ملزوقة في كلمات قصيرة، فـ«العيش السن» ما كانتش تطابق «عيش سن».
  if (starts_with(s, "ال") and len(s) >= 4) {
    s = substr(s, 2, len(s) - 2);
  }
  if (starts_with(s, "و") and len(s) > 3) {
    s = substr(s, 1, len(s) - 1);
  }
  if ((starts_with(s, "ب") or starts_with(s, "ل") or starts_with(s, "ك")) and len(s) > 4) {
    s = substr(s, 1, len(s) - 1);
  }
  return s;
}
```

```fn
function lev(a: string, b: string): number {
  let n = len(a);
  let m = len(b);
  if (n == 0) {
    return m;
  }
  if (m == 0) {
    return n;
  }
  let prev = [];
  let i = 0;
  while (i <= m) {
    push(prev, i);
    i = i + 1;
  }
  i = 1;
  while (i <= n) {
    let cur = [i];
    let j = 1;
    while (j <= m) {
      let cost = 1;
      if (substr(a, i - 1, 1) == substr(b, j - 1, 1)) {
        cost = 0;
      }
      let del = int(at(prev, j)) + 1;
      let ins = int(at(cur, j - 1)) + 1;
      let sub = int(at(prev, j - 1)) + cost;
      let best = del;
      if (ins < best) {
        best = ins;
      }
      if (sub < best) {
        best = sub;
      }
      push(cur, best);
      j = j + 1;
    }
    prev = cur;
    i = i + 1;
  }
  return int(at(prev, m));
}
```

```fn
function drop_w(a: string): string {
  if (starts_with(a, "و") and len(a) > 2) {
    return substr(a, 1, len(a) - 1);
  }
  return a;
}
```

```fn
function stem_ar(a: string): string {
  if (len(a) >= 4 and substr(a, len(a) - 2, 2) == "ات") {
    return substr(a, 0, len(a) - 2);
  }
  if (len(a) >= 5 and substr(a, len(a) - 2, 2) == "ين") {
    return substr(a, 0, len(a) - 2);
  }
  return a;
}
```

```fn
// Dice على الحروف الثلاثية: بيصطاد الغلطات اللي بتبدّل حروف مش جنب بعض،
// واللي المسافة (Levenshtein) بتفشلها لما الكلمة تبقى قصيرة.
function tri_list(s: string): list {
  let out = [];
  let i = 0;
  while (i + 3 <= len(s)) {
    push(out, substr(s, i, 3));
    i = i + 1;
  }
  return out;
}
```

```fn
function dice(a: string, b: string): number {
  let ta = tri_list(a);
  let tb = tri_list(b);
  if (len(ta) == 0 or len(tb) == 0) {
    return 0;
  }
  let used = {};
  let hit = 0;
  for x in ta {
    let k = 0;
    let taken = 0;
    for y in tb {
      if (taken == 0 and str(unwrap_or(get(used, str(k)), "")) != "1" and x == y) {
        taken = 1;
        used = put(used, str(k), "1");
      }
      k = k + 1;
    }
    if (taken == 1) {
      hit = hit + 1;
    }
  }
  return idiv(200 * hit, len(ta) + len(tb));
}
```

```fn
// كام حرف في نفس المكان؟ الغلطة بتحافظ على معظم الحروف في مكانها،
// والكلمة اللي اتغيّر نصها تقريبًا دي كلمة تانية مش غلطة.
function same_pos(a: string, b: string): int {
  if (len(a) != len(b)) {
    return 0;
  }
  let n = 0;
  let i = 0;
  while (i < len(a)) {
    if (substr(a, i, 1) == substr(b, i, 1)) {
      n = n + 1;
    }
    i = i + 1;
  }
  return n;
}
```

```fn
// «مسعقة» و«مسقعة» حرفين متبدلين مكانهم، ودي غلطة شائعة مش كلمة تانية.
function is_swap(a: string, b: string): boolean {
  if (len(a) != len(b) or len(a) < 4) {
    return false;
  }
  let bad = [];
  let i = 0;
  while (i < len(a)) {
    if (substr(a, i, 1) != substr(b, i, 1)) {
      push(bad, i);
    }
    i = i + 1;
  }
  if (len(bad) != 2) {
    return false;
  }
  let p = int_or(str(at(bad, 0)), 0);
  let q = int_or(str(at(bad, 1)), 0);
  if (q != p + 1) {
    return false;
  }
  return substr(a, p, 1) == substr(b, q, 1) and substr(a, q, 1) == substr(b, p, 1);
}
```

```fn
function sim(a: string, b: string): number {
  if (a == b) {
    return 3;
  }
  let aa = stem_ar(drop_w(a));
  let bb = stem_ar(drop_w(b));
  if (aa == bb or aa == b or a == bb) {
    return 3;
  }
  if (len(aa) < 2 or len(bb) < 2) {
    return 0;
  }
  if (strip_al(aa) == strip_al(bb)) {
    return 2;
  }
  // عربيزي: كلمة لاتيني بتتقارن بالحروف الساكنة بتاعة الاسم العربي
  if (is_latin_word(a)) {
    let sa = skeleton(lat_arabizi(a));
    let sb = skeleton(bb);
    if (len(sa) >= 2 and len(sb) >= 2 and sa == sb) {
      return 2;
    }
    if (len(sa) >= 4 and len(sb) >= 4 and lev(sa, sb) <= 1) {
      return 2;
    }
  }
  let diff = len(aa) - len(bb);
  if (diff < 0) {
    diff = 0 - diff;
  }
  if (len(aa) >= 3 and len(bb) >= 3 and diff <= 1) {
    if (starts_with(bb, aa) or starts_with(aa, bb)) {
      return 2;
    }
  }
  if (len(aa) >= 3 and len(bb) >= 3 and lev(aa, bb) <= 1) {
    // الكلمة الطويلة اللي ساقها بقى ٣ حروف («باللحمة» ← «لحم») لازم تتقبل
    // لو الكلمتين الأصليين طوال. كلمة ٤ حروف ساقعة بتحتمل غلطة واحدة بس لو
    // الحرف الأول زي ما هو: «علبة» و«حلبة» كلمتين مختلفتين مش غلطة في «علبة».
    if (len(a) > 4 and len(b) > 4) {
      return 1;
    }
    if (len(aa) >= 4 and substr(aa, 0, 1) == substr(bb, 0, 1)) {
      return 1;
    }
  }
  if (is_swap(aa, bb)) {
    return 1;
  }
  // أسماء الأكل المصري قصيرة (٥–٧ حروف)، وغلطة حرفين فيها كانت بتفشل المطابقة
  // كلها وترجع الاسم الناقص. المسافة ٢ مسموحة من ٦ حروف.
  if (len(aa) >= 6 and len(bb) >= 6 and lev(aa, bb) <= 2) {
    return 1;
  }
  // ٠٫٨٠ Dice: نص الحروف الثلاثية مشتركة تقريبًا، يعني نفس الكلمة بغلطة.
  if (len(aa) >= 4 and len(bb) >= 4 and dice(aa, bb) >= 80) {
    return 1;
  }
  return 0;
}
```

```fn
function phrases(f: map): list {
  let out = [str(get(f, "n"))];
  for a in split(str(get(f, "a")), ",") {
    if (len(trim(a)) > 0) {
      push(out, trim(a));
    }
  }
  return out;
}
```

```fn
function prep(w: string): map {
  let m = {};
  m = put(m, "raw", w);
  let st = stem_ar(drop_w(w));
  m = put(m, "stem", st);
  m = put(m, "noal", strip_al(st));
  m = put(m, "skel", "");
  m = put(m, "lat_skel", "");
  m = put(m, "nrm", "");
  if (is_latin_word(w)) {
    m = put(m, "lat", 1);
  } else {
    m = put(m, "lat", 0);
  }
  return m;
}
```

```fn
function sim_p(a: map, b: map): number {
  let ar = str(get(a, "raw"));
  let br = str(get(b, "raw"));
  if (ar == br) {
    return 3;
  }
  let aa = str(get(a, "stem"));
  let bb = str(get(b, "stem"));
  if (aa == bb or aa == br or ar == bb) {
    return 3;
  }
  if (len(aa) < 2 or len(bb) < 2) {
    return 0;
  }
  if (str(get(a, "noal")) == str(get(b, "noal"))) {
    return 2;
  }
  if (int_or(str(get(a, "lat")), 0) == 1) {
    // السكلتون بيتحسب أول مرة بس، والباقي بياخده من الخريطة
    if (len(str(get(a, "lat_skel"))) == 0) {
      a = put(a, "lat_skel", skeleton(lat_arabizi(ar)));
    }
    if (len(str(get(b, "skel"))) == 0) {
      b = put(b, "skel", skeleton(bb));
    }
    let sa = str(get(a, "lat_skel"));
    let sb = str(get(b, "skel"));
    if (len(sa) >= 2 and len(sb) >= 2 and sa == sb) {
      return 2;
    }
    if (len(sa) >= 4 and len(sb) >= 4 and lev(sa, sb) <= 1) {
      return 2;
    }
  }
  let diff = len(aa) - len(bb);
  if (diff < 0) {
    diff = 0 - diff;
  }
  if (len(aa) >= 3 and len(bb) >= 3 and diff <= 1) {
    if (starts_with(bb, aa) or starts_with(aa, bb)) {
      return 2;
    }
  }
  if (len(aa) >= 3 and len(bb) >= 3 and lev(aa, bb) <= 1) {
    if (len(ar) > 4 and len(br) > 4) {
      return 1;
    }
    if (len(aa) >= 4 and substr(aa, 0, 1) == substr(bb, 0, 1)) {
      return 1;
    }
  }
  // حرفين متبدلين مكانهم في نفس الكلمة (نفس الحروف ونفس الطول): دي أقوى
  // من غلطة عادية، فبتاخد ٢ مش ١. وبنقارن الكلمة الخام كمان لأن شيل «و»
  // البداية بيقصّر «وارك/وراك» لتلات حروف ويسقّط شرط الطول في الفحص.
  if (is_swap(ar, br) or is_swap(aa, bb)) {
    return 2;
  }
  // أسماء الأكل المصري قصيرة (٥–٧ حروف)، وغلطة حرفين فيها كانت بتفشل المطابقة
  // كلها وترجع الاسم الناقص. المسافة ٢ مسموحة من ٦ حروف.
  if (len(aa) >= 6 and len(bb) >= 6 and lev(aa, bb) <= 2) {
    return 1;
  }
  // ٠٫٨٠ Dice: نص الحروف الثلاثية مشتركة تقريبًا، يعني نفس الكلمة بغلطة.
  if (len(aa) >= 4 and len(bb) >= 4 and dice(aa, bb) >= 80) {
    return 1;
  }
  return 0;
}
```

```fn
// اسم الأكلة نفسه بيستحمل غلطتين في ٥ حروف لو ٣ حروف على الأقل في مكانهم:
// «سوانع» ← «كوارع»، «ذصفوط» ← «عصفور». المرادفات لأ، عشان «معلقة» متبقاش
// «مقليّة» وتزوّد طبق مش موجود.
function sim_name(a: map, b: map): number {
  let aa = str(get(a, "stem"));
  let bb = str(get(b, "stem"));
  let ar = str(get(a, "raw"));
  let br = str(get(b, "raw"));
  if (len(ar) < 5 or len(br) < 5) {
    return 0;
  }
  let d = len(aa) - len(bb);
  if (d < 0) {
    d = 0 - d;
  }
  if (d > 1 or lev(aa, bb) > 2) {
    // مسافة الحروف بترفض غلطتين في اسم قصير، والحروف الثلاثية المشتركة
    // بتقيس نفس الحاجة أحسن. نفس عتبة sim وsim_p: ٠٫٨٠ من ٤ حروف.
    if (len(aa) >= 4 and len(bb) >= 4 and dice(aa, bb) >= 80) {
      return 1;
    }
    return 0;
  }
  let short = len(aa);
  if (len(bb) < short) {
    short = len(bb);
  }
  if (short < 4) {
    return 0;
  }
  if (same_pos(aa, bb) < short - 2) {
    // نفس السبب: الحروف اللي في مكانها مش المقياس الوحيد. لو نص الحروف
    // الثلاثية مشترك، دي نفس الكلمة بغلطة مش كلمة تانية.
    if (len(aa) >= 4 and len(bb) >= 4 and dice(aa, bb) >= 80) {
      return 1;
    }
    return 0;
  }
  return 1;
}
```

```fn
// الجدول بيتحضّر مرة واحدة للطلب: تطبيع كل كلمة مرة واحدة بدل مرة لكل توكن.
function prep_rows(): list {
  let out = [];
  for line in table() {
    let f = row(line);
    let ps = [];
    for p in phrases(f) {
      let ws = [];
      for w in tokens(p) {
        push(ws, prep(str(w)));
      }
      let pm = {};
      pm = put(pm, "raw", p);
      if (len(ws) == 1) {
        pm = put(pm, "nrm", norm(p));
      } else {
        pm = put(pm, "nrm", "");
      }
      pm = put(pm, "words", ws);
      push(ps, pm);
    }
    let rm = {};
    rm = put(rm, "f", f);
    rm = put(rm, "phrases", ps);
    if (str(get(f, "conf")) == "عالي") {
      rm = put(rm, "hi", 1);
    } else {
      rm = put(rm, "hi", 0);
    }
    push(out, rm);
  }
  return out;
}
```

```fn
function rows_cached(): list {
  if (prepared_ready == 0) {
    prepared_rows = prep_rows();
    prepared_ready = 1;
  }
  return prepared_rows;
}
```

```fn
// صفات الطبخ مش أسماء أكل: «حاجة ساقعة» مش «مسقعة»، و«بطاطس مقلية» الطبق
// فيها بطاطس مش «مقلية». الكلمة دي لوحدها بتتساب للتقدير أو للسؤال.
function desc_words(): list {
  return ["ساقعه", "سخنه", "مشويه", "مقليه", "مسلوقه", "محمره", "شويه", "مسبكه", "محشيه", "طازج", "طازجه", "وسط", "كبير", "صغير", "حلو", "حلوه", "مالح", "مالحه", "عاديه", "عادي"];
}
```

```fn
function is_desc(w: string): boolean {
  for x in desc_words() {
    if x == w {
      return true;
    }
  }
  return false;
}
```

```fn
// كل كلمة من الجدول لوحدها: بنستخدمها عشان نعرف الكلمة اللي وقعت في وسط
// اسم مركّب هي أكلة (متتخطّاش) ولا كلمة زيادة زي «طبق» و«كده».
function build_known1(): map {
  let out = {};
  for line in table() {
    let f = row(line);
    for p in phrases(f) {
      let ws = [];
      for w in tokens(p) {
        push(ws, prep(str(w)));
      }
      if (len(ws) == 1) {
        out = put(out, str(get(at(ws, 0), "stem")), "1");
      }
    }
  }
  return out;
}
```

```fn
function known1(): map {
  if (known_ready == 0) {
    known_words = build_known1();
    known_ready = 1;
  }
  return known_words;
}
```

```fn
function find(toks: list): list {
  let out = [];
  let rows = rows_cached();
  let pt = [];
  for t in toks {
    let pm2 = prep(str(t));
    pm2 = put(pm2, "nrm", norm(str(t)));
    push(pt, pm2);
  }
  let i = 0;
  while (i < len(toks)) {
    let tok_nrm = str(get(at(pt, i), "nrm"));
    let rows_here = rows;
    if (is_desc(tok_nrm)) {
      rows_here = [];
    }
    let best = {};
    let bestlen = 0;
    let bestspan = 0;
    let bestscore = 0;
    let bestconf = 100;
    // تعادل: قوة المطابقة نفسها (مش الدرجة النهائية) لأكتر من اسم أكلة = قرار.
    // الدرجة النهائية فيها بونصات (+٨ للمرادف اللي هو اسم الأكلة، +١ لـhi)،
    // والبونص مش دليل؛ «سوانع» بتطابق «سبانخ» و«كوارع» بقوة واحدة، وسبانخ
    // كانت بتكسب بفارق ١ من بونص hi — فالتعادل بيتقاس قبل البونص.
    let bestname = "";
    let bestraw = 0;
    let bestlit = 0;
    let tied = 0;
    // أقرب اسم لما مفيش مطابقة: بنعرضه كسؤال بدل ما نسجّل تخمين.
    let nearbest = {};
    let nearbestd = 0;
    // «فيكولا» فيها «كولا»: اسم الجدول جوّه الكلمة اللي قالها.
    // ده مرشّح للسؤال بس، مش مطابقة تتسجل.
    let containbest = {};
    let containlen = 0;
    for r in rows_here {
      let f = get(r, "f");
      for pm in get(r, "phrases") {
        let ws = get(pm, "words");
        let ln = len(ws);
        if (ln > 0 and i + ln <= len(toks)) {
          let ok = true;
          let score = 0;
          let j = 0;
          while (j < ln and ok) {
            let s = sim_p(at(pt, i + j), at(ws, j));
            if (s == 0 and str(get(pm, "raw")) == str(get(f, "n"))) {
              s = sim_name(at(pt, i + j), at(ws, j));
            }
            if (s == 0 and ln == 1) {
              let wa2 = norm(str(get(pm, "raw")));
              let tn2 = tok_nrm;
              if (len(wa2) >= 4 and len(tn2) <= len(wa2) + 3 and contains(tn2, wa2)) {
                if (len(wa2) > containlen) {
                  containlen = len(wa2);
                  containbest = f;
                }
              }
              let sa = str(get(at(pt, i), "stem"));
              let sb = str(get(at(ws, 0), "stem"));
              let dd = len(sa) - len(sb);
              if (dd < 0) {
                dd = 0 - dd;
              }
              // نفس أول حرف: «جوافيا» قريبة من «جوافة»، لكن «عادية» مش «بامية».
              if (len(sa) >= 4 and len(sb) >= 4 and dd <= 2 and substr(sa, 0, 1) == substr(sb, 0, 1)) {
                let dv = dice(sa, sb);
                if (dv > nearbestd) {
                  nearbestd = dv;
                  nearbest = f;
                }
              }
            }
            if (s == 0) {
              ok = false;
            } else {
              score = score + s;
              j = j + 1;
            }
          }
          if (ok) {
            let total = score * 10 + ln * 12;
            // اسم الأكلة نفسه بيكسب على مجرد إنه مرادف لحد تاني:
            // «laban» لازم تبقى لبن مش لبنة.
            if (ln == 1 and str(get(pm, "nrm")) == tok_nrm) {
              total = total + 8;
            }
            // المرادف اللي هو نفس اسم الأكلة بيكسب على مرادف مركّب لحد تاني:
            // «كشري باللصمة» لازم تبقى «كشري باللحمة» مش «كشري بالصوص».
            if (str(get(pm, "raw")) == str(get(f, "n"))) {
              total = total + 8;
            }
            if (int_or(str(get(r, "hi")), 0) == 1) {
              total = total + 1;
            }
            let cnow = idiv(100 * score, 3 * ln);
            let lit = 0;
            if (ln == 1 and str(get(pm, "nrm")) == tok_nrm) {
              lit = 1;
            }
            if (ln > bestlen) {
              best = f;
              bestlen = ln;
              bestspan = ln;
              bestscore = total;
              bestconf = cnow;
              bestname = str(get(f, "n"));
              bestraw = score;
              bestlit = lit;
              tied = 0;
            } else if (ln == bestlen and score == bestraw and str(get(f, "n")) != bestname and bestlit == 0 and lit == 0) {
              // نفس قوة المطابقة لاسم تاني، ومفيش واحد منهم مطابق حرفيًا: بنسأل.
              tied = 1;
            } else if (ln == bestlen and total > bestscore) {
              best = f;
              bestlen = ln;
              bestspan = ln;
              bestscore = total;
              bestconf = cnow;
              bestname = str(get(f, "n"));
              bestraw = score;
              bestlit = lit;
              tied = 0;
            }
          }
          // نافذة كلمتين: اسم من كلمتين بيتقري لو كلمة زيادة (مش أكلة) وقعت
          // بينهم: «ساندوتش طبق كبدة» = «ساندوتش كبدة». الكلمة اللي بتتخطّى
          // لازم تكون مش أكلة ومش رقم، عشان «رز وسمك» متبقاش «رز بلبن».
          if (ok == false and ln == 2 and i + 3 <= len(toks)) {
            let s1 = sim_p(at(pt, i), at(ws, 0));
            let s2 = 0;
            if (s1 > 0) {
              let skip = at(pt, i + 1);
              let st_skip = str(get(skip, "stem"));
              let is_food = 0;
              if (str(unwrap_or(get(known1(), st_skip), "")) == "1") {
                is_food = 1;
              }
              let is_num = 0;
              if (float_or(str(get(skip, "raw")), -1.0) >= 0.0) {
                is_num = 1;
              }
              if (is_food == 0 and is_num == 0) {
                s2 = sim_p(at(pt, i + 2), at(ws, 1));
                if (s2 == 0 and str(get(pm, "raw")) == str(get(f, "n"))) {
                  s2 = sim_name(at(pt, i + 2), at(ws, 1));
                }
              }
            }
            if (s1 > 0 and s2 > 0) {
              // عقوبة صغيرة: المطابقة الملزوقة بتكسب لو الاتنين موجودين.
              let gtotal = (s1 + s2) * 10 + ln * 12 - 6;
              if (str(get(pm, "raw")) == str(get(f, "n"))) {
                gtotal = gtotal + 8;
              }
              if (int_or(str(get(r, "hi")), 0) == 1) {
                gtotal = gtotal + 1;
              }
              let gconf = idiv(100 * (s1 + s2), 3 * ln) - 5;
              if (ln > bestlen or (ln == bestlen and gtotal > bestscore)) {
                best = f;
                bestlen = ln;
                bestspan = 3;
                bestscore = gtotal;
                bestconf = gconf;
                bestname = str(get(f, "n"));
                bestraw = s1 + s2;
                bestlit = 0;
                tied = 0;
              } else if (ln == bestlen and gtotal == bestscore and str(get(f, "n")) != bestname) {
                tied = 1;
              }
            }
          }
        }
      }
    }
    if (bestlen > 0 and tied == 0) {
      let m = {};
      m = put(m, "name", str(get(best, "n")));
      m = put(m, "unit", str(get(best, "u")));
      m = put(m, "kcal", int_or(str(get(best, "k")), 0));
      m = put(m, "grams", int_or(str(get(best, "g")), 150));
      m = put(m, "start", i);
      m = put(m, "len", bestspan);
      m = put(m, "score", bestscore);
      m = put(m, "conf", bestconf);
      m = put(m, "src", str(get(best, "src")));
      m = put(m, "sid", str(get(best, "sid")));
      push(out, m);
      i = i + bestspan;
    } else {
      if (len(keys(containbest)) > 0) {
        // اسم من الجدول جوّه كلمته: بنعرضه كسؤال.
        let cm = {};
        cm = put(cm, "name", str(get(containbest, "n")));
        cm = put(cm, "unit", str(get(containbest, "u")));
        cm = put(cm, "kcal", int_or(str(get(containbest, "k")), 0));
        cm = put(cm, "grams", int_or(str(get(containbest, "g")), 150));
        cm = put(cm, "start", i);
        cm = put(cm, "len", 1);
        cm = put(cm, "score", 30);
        cm = put(cm, "conf", 35);
        cm = put(cm, "src", str(get(containbest, "src")));
        cm = put(cm, "sid", str(get(containbest, "sid")));
        cm = put(cm, "near", 1);
        push(out, cm);
      } else if (nearbestd >= 55 and len(keys(nearbest)) > 0) {
        let nm = {};
        nm = put(nm, "name", str(get(nearbest, "n")));
        nm = put(nm, "unit", str(get(nearbest, "u")));
        nm = put(nm, "kcal", int_or(str(get(nearbest, "k")), 0));
        nm = put(nm, "grams", int_or(str(get(nearbest, "g")), 150));
        nm = put(nm, "start", i);
        nm = put(nm, "len", 1);
        nm = put(nm, "score", nearbestd);
        nm = put(nm, "conf", nearbestd);
        nm = put(nm, "src", str(get(nearbest, "src")));
        nm = put(nm, "sid", str(get(nearbest, "sid")));
        nm = put(nm, "near", 1);
        push(out, nm);
      }
      i = i + 1;
    }
  }
  return out;
}
```

```fn
function ranked(xs: list): list {
  let out = [];
  let pool = [];
  for x in xs {
    push(pool, x);
  }
  while (len(pool) > 0) {
    let bi = 0;
    let bs = 0 - 1;
    let i = 0;
    for x in pool {
      let sc = int_or(str(get(x, "s")), 0);
      if (sc > bs) {
        bs = sc;
        bi = i;
      }
      i = i + 1;
    }
    push(out, at(pool, bi));
    remove_at(pool, bi);
  }
  return out;
}
```

```fn
function search(q: string, limit: number): list {
  let toks = tokens(q);
  let out = [];
  if (len(toks) == 0) {
    return out;
  }
  let pt = [];
  for t in toks {
    push(pt, prep(str(t)));
  }
  for r in rows_cached() {
    let f = get(r, "f");
    let score = 0;
    for pm in get(r, "phrases") {
      let ws = get(pm, "words");
      let hits = 0;
      let sum = 0;
      for w in ws {
        for t in pt {
          let s2 = sim_p(t, w);
          if (s2 > 0) {
            hits = hits + 1;
            sum = sum + s2;
          }
        }
      }
      if (hits > 0 and hits >= len(ws)) {
        let sc = sum * 10 + len(ws) * 20;
        if (sc > score) {
          score = sc;
        }
      }
    }
    if (score > 0) {
      let m = {};
      m = put(m, "n", str(get(f, "n")));
      m = put(m, "u", str(get(f, "u")));
      m = put(m, "k", int_or(str(get(f, "k")), 0));
      m = put(m, "g", int_or(str(get(f, "g")), 150));
      m = put(m, "s", score);
      push(out, m);
    }
  }
  out = ranked(out);
  if (len(out) > limit) {
    let cut = [];
    let i = 0;
    while (i < limit) {
      push(cut, at(out, i));
      i = i + 1;
    }
    return cut;
  }
  return out;
}
```

```fn
function variants(q: string, limit: number): list {
  let out = [];
  let rows = table();
  let i = 0;
  while (i < len(rows) and len(out) < limit) {
    let r = row(str(at(rows, i)));
    let nm = str(get(r, "n"));
    if (contains(nm, q)) {
      let o = {};
      o = put(o, "n", nm);
      o = put(o, "u", str(get(r, "u")));
      o = put(o, "k", int_or(str(get(r, "k")), 0));
      o = put(o, "g", int_or(str(get(r, "g")), 150));
      o = put(o, "p100", int_or(str(get(r, "p100")), 0));
      o = put(o, "src", str(get(r, "src")));
      o = put(o, "sid", str(get(r, "sid")));
      push(out, o);
    }
    i = i + 1;
  }
  return out;
}
```

```fn
function item(name: string): map {
  let want = norm(name);
  for line in table() {
    let f = row(line);
    if (norm(str(get(f, "n"))) == want) {
      return f;
    }
    for a in split(str(get(f, "a")), ",") {
      if (norm(trim(a)) == want) {
        return f;
      }
    }
  }
  return {};
}
```
