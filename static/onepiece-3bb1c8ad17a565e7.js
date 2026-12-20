globalThis.BWPacks.provide("onepiece",function(globalThis){
// One Piece setting trivia. Published names and their order are part of shared scores.
(() => {
  "use strict";
  const V=globalThis.BWVariety;
  const clues={},icons={},definitions={};
  function clue(id,label,icon,meaning){
    clues[id]=label;
    icons[id]=icon;
    definitions[id]={term:label,meaning};
  }
  clue("opLand","An island","beachParasol","One island, including an island nation or sky island. An archipelago is a group of islands.");
  clue("opCity","Town, village or city","colony","A settlement. Use the town’s own name if its island has a different name.");
  clue("opRealm","A kingdom","profileCrown","A country or territory identified as a kingdom, including a former kingdom.");
  clue("opEast","In the East Blue","compass","A location or floating restaurant in the eastern sea where the voyage begins.");
  clue("opParadise","In Paradise","explorerCompass","A location along the first half of the Grand Line, before the crossing under the Red Line.");
  clue("opNew","In the New World","worldTrail","A location in the second half of the Grand Line, beyond Fish-Man Island.");
  clue("opWater","Sea or ocean region","aOcean","A named sea, ocean region or belt of water on the world map.");
  clue("opArc","Names a story arc","storyPage","A place or ship that gives a manga story arc its usual title. You can leave off “Arc”.");
  clue("opShip","A ship","sailboat","A named vessel, including a floating restaurant, a ship that looks like an island or a submarine.");
  clue("opCrew","A pirate crew","crewFlag","A named group that sails under one pirate flag. An alliance of separate crews is different.");
  clue("opGov","Government or Navy","shield","An institution, agency, installation or force that belongs to the World Government or the Marines.");
  clue("opGroup","An organization","playerGroup","An organization, agency, alliance or fleet. Pirate crews count.");
  clue("opCrewShip","A pirate ship","skull","A vessel used as a pirate crew’s ship, even if it was later lost.");
  clue("opStraw","Straw Hat equipment","treasureChest","A ship, vehicle, weapon or personal item used by the Straw Hat crew.");
  clue("opTech","Travel or communication","spyGlass","Navigation tools, personal transport, trains and communication devices. Full-sized ships have their own clue.");
  clue("opWeapon","A named weapon","twoBlades","A weapon with its own name. Swords, crew weapons and Ancient Weapons count.");
  clue("opBlade","A sword","cutPaper","A named sword, including a katana or a black blade.");
  clue("opLore","Lost history","scroll","An Ancient Weapon, a Poneglyph, the final treasure or a term for the lost kingdom and the missing century.");
  clue("opPower","A Devil Fruit","appleIcon","Use the name of a specific fruit. English and Japanese names both work.");
  clue("opLogia","Logia fruit","dailyFlame","A Devil Fruit that lets the user become, create and control a natural substance or force.");
  clue("opPara","Paramecia fruit","magicWand","A Devil Fruit with a special ability outside the animal and natural-element classes. Use its actual class.");
  clue("opZoan","Zoan fruit","aCarnivore","A Devil Fruit that grants animal forms, including ancient and mythical models.");
  clue("opFight","A fighting technique","boxingGlove","A named move, fighting style, type of Haki or one of the Six Powers. Name the technique itself.");
  clue("opGear","A physical item","supplyDrop","A portable tool, personal item or weapon. Excludes fruits, vehicles and Ancient Weapons.");
  clue("opFood","Food in the name","cakeIcon","Look for a food or drink word in the displayed English name. “Fruit” by itself doesn’t count.");
  clue("opAnimal","Animal in the name","cat","The English answer names an animal, animal group or mythical beast.");
  clue("opColor","Color in the name","paintBrush","Look for a color word in the displayed English name, including inside a compound word.");
  clue("opOne","One word","leadTip","Use the displayed name. A hyphenated word counts as one word.");
  clue("opTwo","Two words","partners","Count words separated by spaces in the displayed name.");
  clue("opMany","Three or more words","book","Count words separated by spaces in the displayed name.");
  clue("opVowel","Starts with a vowel","pencil","The displayed name begins with A, E, I, O or U.");
  clue("opS","Starts with S","erasable","Use the first letter of the displayed English name.");
  clue("opPair","Double letter","linkedCuffs","Two identical letters appear side by side in a word of the displayed name.");
  clue("opShort","8 letters or fewer","measure","Count only letters in the displayed name. Spaces, numbers and punctuation don’t count.");
  clue("opLong","15 or more letters","straightEdge","Count only letters in the displayed name. Spaces, numbers and punctuation don’t count.");
  clue("opEnd","Ends in A or O","tickMarks","Use the final letter of the displayed name.");
  const answers=[];
  const add=(text,traits="")=>{
    const [name,...aliases]=text.split("|");
    const words=name.split(" ").length,letters=name.replace(/[^a-z]/gi,"");
    const tags=traits.split(" ").filter(Boolean).map(t=>"op"+t);
    tags.push(words===1?"opOne":words===2?"opTwo":"opMany");
    if(/^[aeiou]/i.test(name))tags.push("opVowel");
    if(/^s/i.test(name))tags.push("opS");
    if(/([a-z])\1/i.test(name))tags.push("opPair");
    if(letters.length<=8)tags.push("opShort");
    if(letters.length>=15)tags.push("opLong");
    if(/[ao]$/i.test(name))tags.push("opEnd");
    if(/blue|red|white|black|green|yellow|orange|purple|pink|violet|gold|silver|gray|grey|brown|crimson|azure/i.test(name))tags.push("opColor");
    if(tags.includes("opArc"))aliases.push(name+" Arc");
    if(tags.includes("opCrew")&&name.endsWith(" Pirates"))aliases.push(name.slice(0,-8)+" Pirate Crew");
    const unique=[...new Set(aliases.filter(a=>a!==name))];
    answers.push({name,aliases:unique,tags,spellings:[name,...unique.filter(a=>a.length>=5)]});
  };
  const section=(base,rows)=>{for(const [s,t=""] of rows)add(s,base+" "+t);};

  section("East",[
    ["Foosha Village|Fusha Village|Windmill Village|Foosha|Fusha","City"],["Dawn Island","Land"],
    ["Goa Kingdom|Goa","Realm"],["Shells Town|Shell Town|Shellstown","City"],
    ["Orange Town","City Arc Food"],["Syrup Village|Syrup","City Arc Food"],["Gecko Islands","Animal"],
    ["Baratie|The Baratie","Ship Arc"],["Arlong Park","Arc"],["Conomi Islands|Konomi Islands"],
    ["Cocoyasi Village|Cocoyashi Village|Coco Village|Cocoyasi|Cocoyashi","City"],
    ["Loguetown|Logue Town|Rogue Town|Roguetown","City Arc"],["Polestar Islands|Polestar Island"],
    ["Shimotsuki Village|Shimotsuki","City"],["Gray Terminal|Grey Terminal"]
  ]);
  section("Water",[
    ["Grand Line|The Grand Line"],["New World|The New World"],["Paradise"],["East Blue"],["West Blue"],
    ["North Blue"],["South Blue"],["All Blue|The All Blue"],["Calm Belt|Calm Belts|The Calm Belt"],
    ["White Sea"],["White-White Sea|White White Sea"],["Florian Triangle|The Florian Triangle","Paradise"]
  ]);
  section("",[
    ["Red Line|The Red Line"],["Reverse Mountain|Reverse Mt","Arc"],["Twin Cape|Twin Capes","Paradise"],
    ["Fish-Man Island|Fishman Island|Fishmen Island|Gyojin Island","Land Arc Animal"],
    ["Ryugu Kingdom|Ryugu|Ryūgū Kingdom","Realm"],["Ryugu Palace|Ryūgū Palace"],
    ["Mary Geoise|Mariejois|Marie Jois|Marijoa|Mariejoa|Mary Geoise Holy Land|Holy Land Mary Geoise","Gov"],
    ["Impel Down|Great Prison|Great Prison Impel Down","Arc Gov"],
    ["Amazon Lily|Amazon Lilly|Island of Women","Land Realm Arc"],
    ["Ohara|O'Hara","Land"],["Tree of Knowledge|The Tree of Knowledge"],
    ["God Valley","Land"],["Sorbet Kingdom|Sorbet","Realm Food"],["Germa Kingdom|Kingdom of Germa","Realm"],
    ["Torino Kingdom|Torino","Land Realm"],["Baltigo|Baltigo Island|Baldigo","Land"],
    ["Flevance|White City","City"],["Lvneel Kingdom|Lvneel|Luvneel Kingdom","Realm"]
  ]);
  section("Paradise",[
    ["Whisky Peak|Whiskey Peak","City Arc Food"],["Cactus Island","Land"],["Little Garden","Land Arc"],
    ["Drum Island|Drum","Land Arc"],["Drum Kingdom","Realm"],["Sakura Kingdom","Realm"],
    ["Alabasta|Arabasta|Alabasta Kingdom|Arabasta Kingdom|Kingdom of Alabasta|Kingdom of Arabasta","Land Realm Arc"],
    ["Sandy Island|Sand Island","Land"],["Alubarna|Alubarna City|Arubarna","City"],["Rainbase|Rain Base","City"],
    ["Nanohana","City"],["Yuba","City"],["Erumalu","City"],["Sandora River|Sandora"],
    ["Jaya","Land Arc"],["Mock Town","City"],["Skypiea|Skypeia|Sky Island|Skypia","Land Arc"],
    ["Upper Yard|Upperyard","Land"],["Angel Island","Land"],["Shandora","City"],
    ["Long Ring Long Land|Long Ring Island|Long Ring Longland","Land Arc"],["Water 7|Water Seven|Water7","City Land Arc"],
    ["Enies Lobby|Ennies Lobby|Judicial Island|Island of Justice","Land Gov Arc"],
    ["Thriller Bark|Thriller Barque","Ship CrewShip Arc"],["Sabaody Archipelago|Sabaody|Shabondy Archipelago|Sabaody Islands","Arc"],
    ["Marineford|Old Marineford|Marine Ford|Marine HQ","Land Gov Arc"],
    ["Banaro Island|Banaro","Land"],["Karakuri Island|Karakuri","Land"],["Baldimore|Baltimore","Realm"],
    ["Momoiro Island|Momoiro","Land"],["Kamabakka Kingdom|Kamabakka Queendom|Kamabakka","Realm"],
    ["Boin Archipelago|Boin Islands"],["Kuraigana Island|Kuraigana","Land"]
  ]);
  section("New",[
    ["Punk Hazard|Punkhazard","Land Arc"],["Dressrosa|Dress Rosa|Dressrosa Kingdom|Kingdom of Dressrosa","Land Realm Arc"],
    ["Green Bit|Greenbit","Land"],["Zou|Zou Island","Land Arc"],["Mokomo Dukedom|Mokomo"],
    ["Totto Land|Tottoland","Realm"],["Whole Cake Island|Whole Cake|WCI","Land Arc Food"],
    ["Cacao Island|Cacao","Land Food"],["Chocolate Town|Chocolat Town|Chocolatown","City Food"],
    ["Biscuits Island|Biscuit Island|Cookie Island","Land Food"],["Nuts Island|Nut Island","Land Food"],["Candy Island","Land Food"],
    ["Cheese Island","Land Food"],["Jam Island","Land Food"],
    ["Wano Country|Wano|Land of Wano|Wano Kuni","Land Arc"],["Onigashima|Oni Island","Land"],
    ["Flower Capital|The Flower Capital","City"],["Kuri"],["Udon","Food"],["Ringo"],["Hakumai"],["Ebisu Town","City"],
    ["Egghead|Egg Head|Egghead Island|Future Island|Future Island Egghead","Land Arc Food"],
    ["Elbaph|Elbaf|Elbaf Island|Elbaph Island|Elbaf Kingdom","Land Realm Arc"],
    ["Hachinosu|Fullalead|Pirate Island|Beehive|Beehive Island","Land"],["Lodestar Island|Lodestar|Road Star Island","Land"],
    ["Laugh Tale|Raftel|Laugh Tale Island","Land"],["Winner Island|Winner","Land"],["Sphinx|Sphinx Island","Land Animal"],
    ["New Marineford|New Marine Ford|New Marine HQ","Gov"],["Kurau City|Claw City","City"]
  ]);

  section("Ship CrewShip",[
    ["Going Merry|Merry|Merry Go|The Going Merry","Straw"],["Thousand Sunny|Sunny|The Thousand Sunny|1000 Sunny","Straw"],
    ["Oro Jackson|The Oro Jackson"],["Moby Dick|The Moby Dick"],["Red Force|The Red Force"],
    ["Polar Tang|The Polar Tang"],["Queen Mama Chanter|Queen Mama Chantier"],["Victoria Punk"],
    ["Saber of Xebec|Sabre of Xebec"],["Big Top|The Big Top"],["Miss Love Duck|Miss Love-Duck","Animal"],
    ["Bezan Black|Black Bezan"],["Dreadnaught Sabre|Dreadnought Saber|Dreadnought Sabre"],
    ["Shark Superb|Shark Superbu","Animal"],["Nostra Castello|Nostra Castelo"],
    ["Perfume Yuda|Perfume Yūda"],["Sexy Foxy"],["Yonta Maria|Yonta Maria Grand Fleet Flagship"]
  ]);
  section("Ship",[
    ["Ark Maxim|Maxim|Ark Maximm"],["Noah|Ship of Promise"],["Wind Granma|Wind Grandma"]
  ]);
  section("Group Crew",[
    ["Straw Hat Pirates|Straw Hats|Strawhat Crew|Straw Hat Crew|Mugiwara no Ichimi|Mugiwara Pirates"],
    ["Red Hair Pirates|Red-Haired Pirates|Red Hair Crew"],["Roger Pirates|Roger's Pirates"],
    ["Whitebeard Pirates|Whitebeard Crew"],["Blackbeard Pirates|Blackbeard Crew"],
    ["Heart Pirates|Heart Crew"],["Kid Pirates|Kidd Pirates"],["Big Mom Pirates|Big Mom Crew"],
    ["Beasts Pirates|Beast Pirates|Animal Kingdom Pirates","Animal"],["Rocks Pirates"],["Kuja Pirates"],
    ["Sun Pirates|The Sun Pirates"],["Arlong Pirates"],["Black Cat Pirates","Animal"],
    ["Buggy Pirates"],["Krieg Pirates|Krieg Armada"],["Rumbar Pirates|Rumba Pirates"],
    ["Foxy Pirates"],["Fire Tank Pirates|Firetank Pirates"],["Donquixote Pirates|Donquixote Family"],
    ["Thriller Bark Pirates"],["Giant Warrior Pirates|Giant Pirates"],["Barto Club|Barto Club Pirates"],
    ["Beautiful Pirates"],["Happo Navy|Happo Marines"],["New Fish-Man Pirates|New Fishman Pirates","Animal"]
  ]);
  section("Group",[
    ["Marines|Marine|Navy|The Navy|The Marines","Gov"],["World Government|WG|The World Government","Gov"],
    ["Cipher Pol|Cypher Pol","Gov"],["CP9|Cipher Pol 9|Cypher Pol 9","Gov"],["CP0|Cipher Pol 0|Cypher Pol 0|Cipher Pol Aigis Zero","Gov"],
    ["SWORD|Marine Sword","Gov"],["Seven Warlords of the Sea|Seven Warlords|Warlords|Shichibukai|Warlords of the Sea|Oka Shichibukai","Gov"],
    ["Revolutionary Army|Revolutionaries|The Revolutionary Army"],["Baroque Works|Baroque Works Organization"],
    ["Cross Guild|The Cross Guild"],["Straw Hat Grand Fleet|Straw Hat Fleet"],["Galley-La Company|Galley La|Galley La Co"],
    ["Franky Family|The Franky Family"],["Germa 66|Germa Double Six"],["Saruyama Alliance|Monkey Mountain Alliance"]
  ]);
  section("Straw",[
    ["Straw Hat|Strawhat|Mugiwara","Gear"],["Clima-Tact|Clima Tact|Climate Baton","Gear Weapon"],
    ["Kabuto|Great Slingshot Kabuto","Gear Weapon"],["Kuro Kabuto|Black Kabuto","Gear Weapon"],
    ["Wado Ichimonji|Wadou Ichimonji|Wado","Gear Blade Weapon"],["Sandai Kitetsu|Kitetsu III|Third Generation Kitetsu","Gear Blade Weapon"],
    ["Enma","Gear Blade Weapon"],["Shusui|Shuusui","Gear Blade Weapon"],["Yubashiri","Gear Blade Weapon"],
    ["Rumble Ball|Rumble Balls","Gear"],["Mini Merry II|Mini Merry 2|Mini Merry","Tech Ship"],
    ["Shark Submerge III|Shark Submerge 3|Shark Submerge","Tech Animal"],["Brachio Tank V|Brachio Tank 5|Brachio Tank","Tech"],
    ["Black Rhino FR-U IV|Black Rhino|Black Rhino 4","Tech Animal"]
  ]);
  section("Weapon Blade Gear",[
    ["Yoru|Black Blade Yoru"],["Gryphon|Griffon|Griffin","Animal"],["Ace Sword|Cutlass Ace"],["Shodai Kitetsu|Kitetsu I"],
    ["Nidai Kitetsu|Kitetsu II"],["Ame no Habakiri|Ame no Habakiri Sword"],["Kikoku"],["Kashu"]
  ]);
  section("Lore",[
    ["Poneglyph|Poneglyphs|Ponegliff"],["Road Poneglyph|Road Poneglyphs|Red Poneglyph"],
    ["One Piece|The One Piece"],["Rio Poneglyph|Rio Poneglyphs"],["Ancient Kingdom|Great Kingdom|The Great Kingdom"],["Void Century|The Void Century|Blank Century"],
    ["Pluton","Weapon Ship"],["Ancient Weapons|Three Ancient Weapons","Weapon"],["Uranus","Weapon"]
  ]);
  section("Tech",[
    ["Log Pose|Logpose","Gear Straw"],["Eternal Pose|Eternal Log Pose","Gear Straw"],["Vivre Card|Vivre Cards|Life Paper","Gear Straw"],
    ["Transponder Snail|Den Den Mushi|Den Den Snail|Denden Mushi","Gear Animal"],["Tone Dial|Sound Dial","Gear"],
    ["Breath Dial","Gear"],["Waver|Waver Bike","Straw"],["Sea Train|Sea Trains"],["Puffing Tom|Sea Train Puffing Tom"],["Rocketman|Rocket Man"]
  ]);
  section("Gear",[
    ["Impact Dial","Straw"],["Reject Dial"],["Flame Dial"],["Flash Dial","Straw"],
    ["Seastone|Sea Prism Stone|Kairoseki|Sea Stone"],["Belly|Berries|Beli|Berry|Bellys"]
  ]);
  section("Fight",[
    ["Gear Second|Gear 2|Gear Two|Second Gear|Gear 2nd"],["Gear Third|Gear 3|Gear Three|Third Gear|Gear 3rd"],
    ["Gear Fourth|Gear 4|Gear Four|Fourth Gear|Gear 4th"],["Gear Fifth|Gear 5|Gear Five|Fifth Gear|Gear 5th"],
    ["Gum-Gum Pistol|Gomu Gomu no Pistol|Gomu Gomu no Pisutoru"],["Gum-Gum Gatling|Gomu Gomu no Gatling|Gum Gum Gatling Gun"],
    ["Red Hawk|Gum Gum Red Hawk|Gomu Gomu no Red Hawk","Animal"],["Diable Jambe|Diable Jump"],["Ifrit Jambe"],
    ["Thunder Bagua|Raimei Hakke"],["Divine Departure|Kamusari"],["Fire Fist|Hiken"],
    ["One Sword Style|Ittoryu|1 Sword Style"],["Two Sword Style|Nitoryu|2 Sword Style"],
    ["Haki"],["Armament Haki|Busoshoku Haki|Busoshoku|Color of Arms|Armament"],
    ["Observation Haki|Kenbunshoku Haki|Kenbunshoku|Mantra|Observation|Color of Observation"],
    ["Conqueror’s Haki|Haoshoku Haki|Haoshoku|Conqueror Haki|Conquerors|Color of the Supreme King|Supreme King Haki"],
    ["Six Powers|Rokushiki|Six Styles"],["Moonwalk|Geppo|Geppou|Sky Walk"],["Shave|Soru"],
    ["Iron Body|Tekkai"],["Finger Pistol|Shigan"],["Tempest Kick|Rankyaku"],["Paper Art|Kami E|Kamie"],
    ["Fish-Man Karate|Fishman Karate|Gyojin Karate","Animal"],["Three Sword Style|Santoryu|Santoryuu|3 Sword Style"],
    ["Black Leg Style|Black Leg"],["Dragon Claw Fist|Ryusoken","Animal"],["Electro|Electro Technique"]
  ]);

  function fruit(kind,rows){
    for(const [name,jp,variants="",extra=""] of rows){
      const aliases=[jp.includes(" no Mi")?jp:jp+" no Mi",jp,name,...variants.split("|")].filter(Boolean);
      const [stem,model]=name.split(", Model: ");
      const title=stem+" Fruit"+(model?", Model: "+model:"");
      if(!model)aliases.push(stem.split("-")[0]+" Fruit");
      add([title,...aliases].join("|"),"Power "+kind+" "+extra);
    }
  }
  fruit("Logia",[
    ["Flame-Flame","Mera Mera","Fire Fire Fruit|Flare Flare Fruit|Fire Fruit|Flame Flame"],
    ["Smoke-Smoke","Moku Moku","Plume Plume Fruit|Smoke Smoke"],["Sand-Sand","Suna Suna","Sand Sand"],
    ["Rumble-Rumble","Goro Goro","Lightning Fruit|Thunder Fruit|Rumble Rumble|Lightning Lightning Fruit"],
    ["Ice-Ice","Hie Hie","Chilly Chilly Fruit|Ice Ice"],["Dark-Dark","Yami Yami","Darkness Fruit|Dark Dark"],
    ["Glint-Glint","Pika Pika","Light Fruit|Light Light Fruit|Glint Glint"],["Magma-Magma","Magu Magu","Lava Fruit|Mag Mag Fruit|Magma Magma"],
    ["Swamp-Swamp","Numa Numa"],["Gas-Gas","Gasu Gasu"],["Snow-Snow","Yuki Yuki"],
    ["Woods-Woods","Mori Mori","Forest Fruit|Forest Forest Fruit|Wood Wood Fruit"],["Soot-Soot","Susu Susu"]
  ]);
  fruit("Para",[
    ["Chop-Chop","Bara Bara","Split Split Fruit|Chop Chop"],["Flower-Flower","Hana Hana","Bloom Bloom Fruit|Flower Flower"],
    ["Op-Op","Ope Ope","Operation Fruit|Op Op|Op Op no Mi|Ope Ope Fruit"],["Tremor-Tremor","Gura Gura","Quake Quake Fruit|Quake Fruit|Tremor Tremor"],
    ["Paw-Paw","Nikyu Nikyu","Paw Paw"],["String-String","Ito Ito","Thread Thread Fruit|String String"],
    ["Shadow-Shadow","Kage Kage"],["Revive-Revive","Yomi Yomi","Revival Fruit"],["Soul-Soul","Soru Soru"],
    ["Love-Love","Mero Mero"],["Venom-Venom","Doku Doku","Poison Fruit|Poison Poison Fruit"],
    ["Bomb-Bomb","Bomu Bomu"],["Barrier-Barrier","Bari Bari"],["Clear-Clear","Suke Suke","Invisible Fruit"],
    ["Mochi-Mochi","Mochi Mochi","","Food"],["Bis-Bis","Bisu Bisu","Biscuit Fruit|Biscuit Biscuit Fruit"],
    ["Butter-Butter","Bata Bata","","Food"],["Cream-Cream","Kuri Kuri","","Food"],
    ["Cook-Cook","Kuku Kuku"],
    ["Door-Door","Doa Doa"],["Slow-Slow","Noro Noro"],["Magnet-Magnet","Jiki Jiki"],
    ["Hobby-Hobby","Hobi Hobi","Toy Fruit"],["Castle-Castle","Shiro Shiro"],["Mirror-Mirror","Mira Mira"],
    ["Press-Press","Zushi Zushi","Gravity Fruit|Gravity Gravity Fruit"],["Wax-Wax","Doru Doru"]
  ]);
  fruit("Zoan",[
    ["Human-Human, Model: Nika","Hito Hito no Mi Model Nika","Gum Gum Fruit|Gomu Gomu no Mi|Gomu Gomu|Rubber Fruit|Gum Gum|Nika Fruit|Gomu Gomu Fruit|Human Human Fruit Model Nika|Hito Hito no Mi Nika"],
    ["Human-Human","Hito Hito","Human Human"],["Bird-Bird, Model: Phoenix","Tori Tori no Mi Model Phoenix","Phoenix Fruit|Tori Tori no Mi Model Fushicho|Phoenix","Animal"],
    ["Fish-Fish, Model: Azure Dragon","Uo Uo no Mi Model Seiryu","Azure Dragon Fruit|Uo Uo no Mi|Dragon Fruit|Fish Fish Fruit Model Seiryu","Animal"],
    ["Cat-Cat, Model: Leopard","Neko Neko no Mi Model Leopard","Leopard Fruit|Neko Neko no Mi Model Hyō","Animal"],
    ["Ox-Ox, Model: Giraffe","Ushi Ushi no Mi Model Giraffe","Giraffe Fruit|Ushi Ushi no Mi Model Kirin","Animal"],
    ["Horse-Horse","Uma Uma","","Animal"],["Elephant-Elephant","Zou Zou","","Animal"],
    ["Mole-Mole","Mogu Mogu","","Animal"],["Turtle-Turtle","Kame Kame","","Animal"],
    ["Dog-Dog, Model: Wolf","Inu Inu no Mi Model Wolf","Wolf Fruit|Inu Inu no Mi Model Okami","Animal"],
    ["Dragon-Dragon, Model: Allosaurus","Ryu Ryu no Mi Model Allosaurus","Allosaurus Fruit","Animal"]
  ]);

  V.icons.onepiece=icons;
  V.definitions.onepiece=definitions;
  V.themes.push({
    id:"onepiece", title:"One Piece", singular:"One Piece term", clues, answers, boards:[],
    studySpelling(input){return input.trim().replace(/^the\s+/i,"").replace(/\s+arc$/i,"");}
  });
})();

});
