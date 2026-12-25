"""Build a small TrueType subset of a local Noto Sans CJK SC for ReportLab."""
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from pathlib import Path
import hashlib,os
def makefont(root,text,bold=False):
    style='Bold' if bold else 'Regular'
    source=Path(os.getenv('CJK_FONT_DIR','/usr/share/fonts/opentype/noto'))/('NotoSansCJK-'+style+'.ttc')
    chars=''.join(sorted(set(text))) + ''.join(map(chr,range(32,127)))
    name='ParkCJK'+style
    path=root/(name+'-'+hashlib.sha256(chars.encode()).hexdigest()[:12]+'.ttf')
    if path.exists():return str(path)
    ot=TTFont(source,fontNumber=2)
    options=subset.Options()
    options.layout_features=[]
    ss=subset.Subsetter(options=options);ss.populate(text=chars);ss.subset(ot)
    cmap=ot.getBestCmap();order=ot.getGlyphOrder();gs=ot.getGlyphSet()
    new=FontBuilder(ot['head'].unitsPerEm,isTTF=True)
    new.setupGlyphOrder(order);new.setupCharacterMap(cmap)
    gly={}
    for n in order:
        pen=TTGlyphPen(None)
        gs[n].draw(Cu2QuPen(pen,1.0,reverse_direction=True))
        gly[n]=pen.glyph()
    new.setupGlyf(gly);new.setupHorizontalMetrics(ot['hmtx'].metrics)
    new.setupHorizontalHeader(ascent=880,descent=-120)
    new.setupNameTable(dict(familyName=name,styleName=style,fullName=name,psName=name,uniqueFontIdentifier=name))
    new.setupOS2(sTypoAscender=880,sTypoDescender=-120,usWinAscent=1160,usWinDescent=288)
    new.setupPost();new.setupMaxp();new.save(str(path))
    return str(path)
