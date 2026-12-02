# Botanical traits of every single-plant herbal page, coded by eye from the page images (first pass, in folio order).
# root: T taproot, B bulb, R rhizome/horizontal rootstock, U tuber(s), F fibrous, X other
# stem: S single, Br single and branched, M several stems
# arr (leaf arrangement): A alternate, O opposite, W whorl or crown, Bas basal rosette, One a single leaf
# leaf: lin linear, lan lanceolate, ov ovate/oblong, rnd round/kidney, hrt heart/arrow, palm palmate or lobed,
#       pinn pinnate (compound), dis deeply cut, none
# margin: E entire, T toothed, L lobed
# flower: umb umbel, comp composite head, bell bell or tube, spike spike or raceme, single, cluster, none
# fcol: letters b blue, r red, w white or unpainted, y yellow/brown, g green, n none
# fruit: 1 visible berries, pods or capsules; wrap: 1 if the text follows the outline of the drawing (drawing first)
CODES = '''
f1v  R Br O ov E single wy 0 1
f2r  F Br A dis L comp wy 0 1
f2v  R S One rnd E bell w 0 1
f3r  F S A pinn T none n 0 1
f3v  R S O palm L bell b 0 1
f4r  F M O lan E cluster r 0 1
f4v  U Br A lin E bell b 0 1
f5r  R S Bas ov E single b 0 0
f5v  U Br A palm L single r 0 0
f6r  F S A dis L bell r 1 1
f6v  F Br A palm L cluster b 1 1
f7r  T S One palm E none n 0 1
f7v  T S Bas ov T single r 0 0
f8r  F S A hrt T none n 0 1
f8v  F Br A lan E bell rb 0 1
f9r  T M A palm L spike r 0 1
f9v  F Br O dis T single b 0 1
f10r U S A ov E comp b 0 1
f10v R Br A ov E bell b 0 0
f11r R M A ov T cluster b 0 0
f11v F S W ov E single b 0 1
f13r U S Bas rnd L spike bw 0 0
f13v F M A ov E cluster b 0 0
f14r R S Bas lin E single rb 0 1
f14v R M Bas dis T cluster w 0 0
f15r T S A dis L single by 1 1
f15v F S W ov E spike w 0 1
f16r R M A palm T spike r 0 1
f16v B M One none E comp br 0 1
f17r F S O lin E bell b 0 1
f17v U S A hrt E spike r 1 1
f18r F S A ov E comp br 0 1
f18v R Br A palm L comp wr 0 1
f19r F S Bas pinn E single b 1 1
f19v T S W lin E single b 0 1
f20r F M A pinn E spike br 1 0
f20v B Br A lin E umb b 0 1
f21r F M A ov E cluster y 0 0
f21v U Br A pinn L bell br 0 0
f22r F M A rnd E spike rb 1 1
f22v R S A ov E single by 0 1
f23r R M A palm L cluster b 0 0
f23v F Br A rnd T single b 0 1
f24r F M A hrt L comp w 0 1
f24v U M A rnd E cluster b 0 1
f25r F S O ov T single r 0 0
f25v F S Bas lan E none n 0 0
f26r T M A rnd T spike b 1 1
f26v F M A pinn E cluster b 0 0
f27r F S A lan T single b 0 1
f27v U Br A lan T comp rb 0 1
f28r U S W ov L spike wr 0 1
f28v F S W lan E spike n 0 0
f29r F S Bas ov T spike r 1 1
f29v R S O dis T bell gb 0 1
f30r F M A lan E bell b 0 1
f30v R S O pinn T cluster w 1 1
f31r R S A ov T comp wy 0 1
f31v F M A dis L comp w 0 0
f32r F Br A ov E cluster b 0 1
f32v T S A palm L bell b 0 1
f33r R M A hrt E comp gw 1 0
f33v F M A palm L comp by 0 1
f34r F Br A palm T comp b 0 1
f34v R Br A rnd E comp wy 1 0
f35r F S One rnd T single br 0 1
f35v R M A palm L cluster b 1 1
f36r R M A palm L single b 0 1
f36v F Br A palm E spike y 0 1
f37r F S A lan E cluster r 1 1
f37v T S O rnd T single br 0 1
f38r F S One dis T single w 0 1
f38v F S A ov E comp b 0 1
f39r R M Bas lan E bell b 0 0
f39v F S A ov E umb bw 0 1
f40r F S O dis L comp b 0 1
f40v U M Bas palm T comp rb 0 1
f41r T S O dis L none n 0 0
f41v U M A dis L umb b 0 1
f42r R S A ov E single r 0 1
f42v F S W ov E single y 0 1
f43r F M A ov E comp wy 0 0
f43v F M A lan L spike bw 0 0
f44r R S W lan E single w 0 1
f44v T S W ov L bell rw 0 1
f45r R M A hrt E spike b 0 0
f45v R M A ov T spike b 0 1
f46r R M A lan E comp w 0 0
f46v F Br Bas lan T comp bw 0 0
f47r T S A rnd L none n 0 1
f47v T M Bas ov E single b 0 1
f48r F Br A palm L comp w 0 0
f48v F M A dis L single by 0 1
f49r U M A rnd E bell br 0 1
f49v U S W rnd E single b 0 1
f50r F S O ov T comp b 0 0
f50v F S Bas ov E bell b 0 1
f51r T S A dis L umb rw 0 1
f51v R S A lin E spike b 0 1
f52r R M A lan E single b 0 1
f52v T S A rnd T none n 0 1
f53r X Br A lan T comp rw 0 1
f53v F S O lan T comp rb 0 1
f54r F Br A pinn T spike gr 0 1
f54v U S A lan E bell b 0 1
f55r F M A palm L single rb 0 0
f55v F S W lan T spike br 0 1
f56r X S A none E single b 0 1
f56v U S O dis L single bw 0 1
f57r R Br A palm L bell b 0 0
f65r U Br A palm T umb w 0 0
f65v F M A lin E comp gb 0 1
f66v T S O dis L bell b 0 0
f87r T S W ov E cluster bw 0 1
f87v T M Bas dis L umb r 0 1
f90v2 T Br A pinn E comp wg 0 1
f90v1 R S A pinn E single b 0 1
f93r F S O ov E comp y 0 1
f93v U M A lin E cluster r 1 1
f94r T M Bas pinn L cluster b 1 0
f95v2 F Br O ov T umb w 1 1
f95v1 R M A dis L spike b 0 0
f96r R S W lin E single b 0 1
f96v U M A hrt E cluster r 1 1
'''
FIELDS = ['root', 'stem', 'arr', 'leaf', 'margin', 'flower', 'fcol', 'fruit', 'wrap']
def load():
    out = {}
    for line in CODES.strip().splitlines():
        p = line.split()
        out[p[0]] = dict(zip(FIELDS, p[1:]))
    return out
