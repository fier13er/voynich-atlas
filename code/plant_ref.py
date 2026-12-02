# Medicinal plants known in Europe and the Mediterranean in the 15th century (Dioscorides, De materia medica; the Salernitan
# Circa instans; the herbal tradition of the Tractatus de herbis and the Carrara herbal), coded with the same traits as the
# Voynich drawings (see plant_codes.py). src: D Dioscorides, C Circa instans, B both. Traits describe the living plant as an
# herbal painter would show it; where a plant varies, the commonest form is coded.
REF = '''
Atropa belladonna|البلادونا|Solanaceae|T Br A ov E bell y 1|D
Hyoscyamus niger|البنج الأسود|Solanaceae|T Br A ov L bell y 1|B
Mandragora officinarum|اليبروح (اللفاح)|Solanaceae|T S Bas ov E single b 1|B
Solanum nigrum|عنب الثعلب|Solanaceae|F Br A ov T cluster w 1|B
Datura stramonium|الداتورة|Solanaceae|T Br A ov T bell w 1|-
Physalis alkekengi|الكاكنج|Solanaceae|R Br A ov E single w 1|B
Centaurea cyanus|القنطريون العنبري|Asteraceae|T Br A lan E comp b 0|C
Centaurea centaurium|القنطريون الكبير|Asteraceae|T Br A dis L comp r 0|D
Calendula officinalis|الآذريون|Asteraceae|T Br A ov E comp y 0|C
Matricaria chamomilla|البابونج|Asteraceae|F Br A dis L comp wy 0|B
Artemisia absinthium|الأفسنتين|Asteraceae|R Br A dis L cluster y 0|B
Artemisia vulgaris|البرنجاسف|Asteraceae|R Br A dis L spike y 0|B
Tanacetum vulgare|حشيشة الدود|Asteraceae|R Br A pinn T umb y 0|-
Achillea millefolium|ذيل الفأر (الأخيليا)|Asteraceae|R S A dis L umb w 0|D
Arctium lappa|الأرقطيون|Asteraceae|T Br A hrt E comp r 1|D
Carduus / Cirsium|الشوك|Asteraceae|T Br A dis T comp r 0|D
Cnicus benedictus|الشوك المبارك|Asteraceae|T Br A dis T comp y 0|-
Cynara cardunculus|الخرشوف البري|Asteraceae|T S A dis T comp b 0|D
Tussilago farfara|حشيشة السعال|Asteraceae|R M Bas rnd T comp y 0|D
Inula helenium|الراسن|Asteraceae|T S A ov T comp y 0|B
Arnica montana|الأرنيكا|Asteraceae|R S Bas ov E comp y 0|-
Tragopogon|لحية التيس|Asteraceae|T S A lin E comp y 0|D
Cichorium intybus|الهندباء|Asteraceae|T Br A dis T comp b 0|B
Lactuca virosa|الخس البري|Asteraceae|T Br A dis T comp y 0|B
Bellis perennis|الأقحوان الصغير|Asteraceae|F N Bas ov T comp w 0|-
Gnaphalium|الأذان|Asteraceae|F M A lan E cluster w 0|D
Hieracium|بوق الصقر|Asteraceae|F S Bas ov T comp y 0|D
Helichrysum stoechas|الحشيشة الذهبية|Asteraceae|F M A lin E cluster y 0|D
Eryngium campestre|القرصعنة|Apiaceae|T Br A dis T comp b 0|D
Daucus carota|الجزر البري|Apiaceae|T Br A pinn L umb w 0|B
Foeniculum vulgare|الشمر|Apiaceae|T Br A dis L umb y 0|B
Anethum graveolens|الشبت|Apiaceae|T S A dis L umb y 0|B
Coriandrum sativum|الكزبرة|Apiaceae|T Br A dis L umb w 0|B
Apium graveolens|الكرفس|Apiaceae|T Br A pinn T umb w 0|B
Petroselinum crispum|البقدونس|Apiaceae|T Br A pinn T umb y 0|B
Pimpinella anisum|الأنيسون|Apiaceae|T Br A pinn T umb w 0|B
Conium maculatum|الشوكران|Apiaceae|T Br A dis L umb w 0|D
Heracleum sphondylium|الحرشف الأشعر|Apiaceae|T Br A pinn L umb w 0|D
Ferula|الكلخ|Apiaceae|T S A dis L umb y 0|D
Malva sylvestris|الخبيزة|Malvaceae|T Br A palm T single r 0|B
Althaea officinalis|الختمية|Malvaceae|T S A ov T single w 0|B
Viola tricolor|البنفسج ثلاثي الألوان|Violaceae|F Br A ov T single by 0|-
Viola odorata|البنفسج|Violaceae|R N Bas hrt T single b 0|B
Paeonia officinalis|الفاوانيا|Paeoniaceae|U Br A dis E single r 1|B
Helleborus niger|الخربق الأسود|Ranunculaceae|R N Bas palm T single w 0|B
Veratrum album|الخربق الأبيض|Melanthiaceae|R S A ov E spike w 0|B
Delphinium staphisagria|زبيب الجبل|Ranunculaceae|T Br A palm L spike b 1|B
Aquilegia vulgaris|الأقلاجيا (العائق)|Ranunculaceae|R Br A pinn L bell b 0|-
Aconitum napellus|خانق الذئب|Ranunculaceae|U S A palm L spike b 0|D
Ranunculus|الحوذان|Ranunculaceae|F Br A palm L single y 0|D
Anemone coronaria|شقائق النعمان|Ranunculaceae|U S Bas dis L single r 0|D
Nigella sativa|الحبة السوداء|Ranunculaceae|T Br A dis L single b 1|B
Actaea spicata|الأكتيا|Ranunculaceae|R S A pinn T spike w 1|-
Papaver somniferum|الخشخاش|Papaveraceae|T S A ov T single w 1|B
Papaver rhoeas|شقائق الحقل|Papaveraceae|T Br A dis T single r 1|D
Chelidonium majus|عروق الصباغين|Papaveraceae|R Br A pinn L single y 1|D
Fumaria officinalis|الشاهترج|Papaveraceae|T Br A dis L spike r 0|B
Geranium robertianum|إبرة الراعي|Geraniaceae|F Br O palm L single r 0|D
Hypericum perforatum|العرن (الهيوفاريقون)|Hypericaceae|R Br O ov E cluster y 0|B
Origanum dictamnus|المشكطرامشير|Lamiaceae|F M O rnd E spike r 0|B
Mentha|النعناع|Lamiaceae|R M O ov T spike r 0|B
Mentha pulegium|الفوذنج|Lamiaceae|R M O ov T cluster r 0|B
Salvia officinalis|المريمية|Lamiaceae|F Br O ov T spike b 0|B
Rosmarinus officinalis|إكليل الجبل|Lamiaceae|F Br O lin E cluster b 0|B
Lavandula|الخزامى|Lamiaceae|F Br O lin E spike b 0|B
Thymus|الصعتر|Lamiaceae|F Br O lin E cluster r 0|B
Hyssopus officinalis|الزوفا|Lamiaceae|F Br O lin E spike b 0|B
Marrubium vulgare|الفراسيون|Lamiaceae|F Br O rnd T cluster w 0|B
Melissa officinalis|الترنجان|Lamiaceae|R Br O ov T cluster w 0|C
Teucrium chamaedrys|الكمادريوس|Lamiaceae|R M O ov T spike r 0|D
Leonurus cardiaca|ذيل الأسد|Lamiaceae|R S O palm L cluster r 0|-
Betonica officinalis|البطونيقا|Lamiaceae|R S O ov T spike r 0|B
Verbena officinalis|رعي الحمام|Verbenaceae|T Br O dis L spike b 0|B
Borago officinalis|لسان الثور|Boraginaceae|T Br A ov E single b 0|C
Anchusa|شنجار|Boraginaceae|T Br A lan E single b 0|D
Symphytum officinale|السنفيتون|Boraginaceae|T Br A lan E bell b 0|D
Lithospermum officinale|الحب الصخري|Boraginaceae|R Br A lan E single w 1|D
Echium vulgare|لسان الحية|Boraginaceae|T S A lan E spike b 0|D
Cynoglossum officinale|لسان الكلب|Boraginaceae|T S A lan E cluster r 1|D
Pulmonaria officinalis|حشيشة الرئة|Boraginaceae|R M Bas ov E bell b 0|-
Plantago major|لسان الحمل|Plantaginaceae|F N Bas ov E spike y 0|B
Veronica officinalis|الفيرونيكا|Plantaginaceae|F M O ov T spike b 0|-
Polygonum bistorta|البستورتا|Polygonaceae|R S Bas ov E spike r 0|D
Rumex|الحماض|Polygonaceae|T S A lan E spike r 1|B
Rheum|الراوند|Polygonaceae|R S Bas rnd L spike w 0|B
Urtica dioica|القراص|Urticaceae|R S O hrt T spike g 0|B
Parietaria officinalis|حشيشة الجدار|Urticaceae|F Br A ov E cluster g 0|D
Cannabis sativa|القنب|Cannabaceae|T S O palm T spike g 0|D
Ricinus communis|الخروع|Euphorbiaceae|T Br A palm T cluster r 1|B
Euphorbia|اليتوع|Euphorbiaceae|T Br A lan E umb y 0|B
Aristolochia|الزراوند|Aristolochiaceae|U M A hrt E bell y 1|B
Asarum europaeum|الأسارون|Aristolochiaceae|R N Bas rnd E bell r 0|B
Lilium candidum|الزنبق الأبيض|Liliaceae|B S A lan E bell w 0|B
Urginea maritima|العنصل|Asparagaceae|B N Bas lan E spike w 0|B
Asphodelus|البروق|Asphodelaceae|U S Bas lin E spike w 0|D
Colchicum autumnale|السورنجان|Colchicaceae|B N Bas lan E bell r 0|B
Crocus sativus|الزعفران|Iridaceae|B N Bas lin E single b 0|B
Iris|السوسن|Iridaceae|R S Bas lin E single b 0|B
Gladiolus|الدلبوث|Iridaceae|B S Bas lin E spike r 0|D
Narcissus|النرجس|Amaryllidaceae|B S Bas lin E single w 0|D
Allium sativum|الثوم|Amaryllidaceae|B S Bas lin E umb w 0|B
Allium cepa|البصل|Amaryllidaceae|B S Bas lin E umb w 0|B
Arum maculatum|اللوف|Araceae|U S Bas hrt E spike r 1|B
Dracunculus vulgaris|اللوف الحيي|Araceae|U S A pinn E spike r 1|D
Colocasia esculenta|القلقاس|Araceae|U S Bas hrt E spike y 0|D
Acorus calamus|الوج|Acoraceae|R N Bas lin E spike y 0|B
Nymphaea|النيلوفر|Nymphaeaceae|R S One rnd E single w 0|B
Sagittaria sagittifolia|رأس السهم|Alismataceae|U S Bas hrt E cluster w 0|-
Menyanthes trifoliata|البرسيم المائي|Menyanthaceae|R S Bas ov E spike w 0|-
Paris quadrifolia|عنب الثعلب الرباعي|Melanthiaceae|R S W ov E single g 1|-
Polygonatum|خاتم سليمان|Asparagaceae|R S A ov E bell w 1|D
Convallaria majalis|زنبق الوادي|Asparagaceae|R S Bas ov E bell w 1|-
Ruscus aculeatus|الآس البري|Asparagaceae|R M A ov E single g 1|D
Smilax aspera|العشبة (الفشاغ)|Smilacaceae|R M A hrt T cluster r 1|D
Asparagus|الهليون|Asparagaceae|R M A lin E single g 1|B
Tamus communis|كرمة السفاح السوداء|Dioscoreaceae|U M A hrt E cluster r 1|D
Bryonia dioica|الفاشرا (الكرمة البيضاء)|Cucurbitaceae|U M A palm L cluster r 1|B
Ecballium elaterium|القثاء البري|Cucurbitaceae|T M A hrt T single y 1|B
Cyclamen|بخور مريم|Primulaceae|U N Bas hrt E single r 0|B
Primula veris|زهرة الربيع|Primulaceae|R N Bas ov T umb y 0|-
Anagallis arvensis|عين الجمل|Primulaceae|F Br O ov E single r 0|D
Gentiana lutea|الجنطيانا|Gentianaceae|T S O ov E cluster y 0|B
Centaurium erythraea|القنطريون الصغير|Gentianaceae|F Br O ov E umb r 0|D
Valeriana officinalis|الناردين البري|Caprifoliaceae|R S O pinn T umb w 0|B
Scabiosa / Knautia|الجربية|Caprifoliaceae|T Br O dis L comp b 0|-
Dipsacus|مشط الراعي|Caprifoliaceae|T S O lan T comp b 0|D
Sambucus ebulus|الخمان الصغير|Adoxaceae|R M O pinn T umb w 1|D
Sambucus nigra|البيلسان|Adoxaceae|R Br O pinn T umb w 1|B
Rubia tinctorum|الفوة|Rubiaceae|R Br W lan T cluster y 1|B
Galium|الغاليون|Rubiaceae|F M W lin E cluster y 0|D
Potentilla erecta|التورمنتيل|Rosaceae|R Br A palm T single y 0|-
Agrimonia eupatoria|الغافث|Rosaceae|R S A pinn T spike y 0|D
Geum urbanum|حشيشة المبارك|Rosaceae|R Br A pinn T single y 0|-
Fragaria vesca|الفراولة البرية|Rosaceae|F N Bas pinn T single w 1|-
Rubus|العليق|Rosaceae|R M A pinn T cluster w 1|B
Rosa|الورد|Rosaceae|R Br A pinn T single r 1|B
Glycyrrhiza glabra|عرق السوس|Fabaceae|R Br A pinn E spike b 0|B
Trigonella foenum-graecum|الحلبة|Fabaceae|T Br A pinn T single w 1|B
Lupinus|الترمس|Fabaceae|T S A palm E spike b 1|D
Convolvulus scammonia|السقمونيا|Convolvulaceae|T M A hrt E bell w 0|B
Convolvulus arvensis|اللبلاب الحقلي|Convolvulaceae|R M A hrt E bell w 0|-
Cuscuta|الكشوث|Convolvulaceae|X M A none E cluster w 0|B
Hedera helix|اللبلاب|Araliaceae|F M A palm L umb y 1|B
Vinca minor|عناقية الصغرى|Apocynaceae|R M O ov E single b 0|D
Saponaria officinalis|عرق الحلاوة (الصابونية)|Caryophyllaceae|R S O lan E cluster r 0|D
Silene / Lychnis|السيلين|Caryophyllaceae|F Br O lan E single r 0|D
Herniaria glabra|حشيشة الفتق|Caryophyllaceae|T M O ov E cluster g 0|-
Sedum|الحي العالم|Crassulaceae|F M A ov E cluster y 0|D
Sempervivum|حي العالم الكبير|Crassulaceae|F N Bas ov E cluster r 0|D
Capparis spinosa|الكبر|Capparaceae|T M A rnd E single w 1|B
Lunaria annua|الفضية|Brassicaceae|T Br A hrt T cluster r 1|-
Nasturtium officinale|القرة|Brassicaceae|F M A pinn E cluster w 0|B
Sinapis|الخردل|Brassicaceae|T Br A dis L spike y 1|B
Raphanus|الفجل|Brassicaceae|T Br Bas dis L spike w 1|B
Equisetum|ذنب الخيل|Equisetaceae|R M W lin E spike g 0|D
Polypodium vulgare|البسفايج|Polypodiaceae|R M Bas pinn E none n 0|B
Adiantum capillus-veneris|كزبرة البئر|Pteridaceae|R M Bas pinn E none n 0|B
Asplenium scolopendrium|لسان الأيل|Aspleniaceae|R M Bas lan E none n 0|B
Osmunda regalis|السرخس الملكي|Osmundaceae|R M Bas pinn E spike y 0|-
Botrychium lunaria|سرخس القمر|Ophioglossaceae|R S One pinn E spike y 0|-
Dryopteris filix-mas|السرخس الذكر|Dryopteridaceae|R M Bas pinn T none n 0|B
Ruta graveolens|السذاب|Rutaceae|F Br A dis E cluster y 1|B
Dictamnus albus|الفوتنج الأبيض|Rutaceae|R S A pinn T spike w 1|-
Arctostaphylos uva-ursi|عنب الدب|Ericaceae|F M A ov E cluster w 1|-
Cyperus longus|السعد|Cyperaceae|U M Bas lin E umb y 0|B
Orchis|الخصى (السحلبية)|Orchidaceae|U S Bas lan E spike r 0|B
Crithmum maritimum|شمر البحر|Apiaceae|T Br A dis E umb w 0|D
Bryophyllum / Sedum telephium|التليفيون|Crassulaceae|R S A ov T cluster r 0|D
'''
FIELDS = ['root', 'stem', 'arr', 'leaf', 'margin', 'flower', 'fcol', 'fruit']
def load():
    out = []
    for line in REF.strip().splitlines():
        lat, ar, fam, tr, src = line.split('|')
        out.append({'latin': lat, 'arabic': ar, 'family': fam, 'src': src, **dict(zip(FIELDS, tr.split()))})
    return out
