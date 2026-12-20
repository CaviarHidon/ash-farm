"""Ordinary street uses. IDs are shared by the building survey, signs and furniture."""

_USES = (
    ("LAUNDRY", "洗衣铺"), ("PROVISIONS", "杂货铺"), ("PHARMACY", "药房"),
    ("RADIO", "无线电维修铺"), ("CANTEEN", "食堂"), ("BOOKS", "旧书室"),
    ("LODGING", "宿舍"), ("SOCIAL CLUB", "休息厅"), ("NURSERY", "育苗间"),
    ("WATER", "净水站"),
    ("BAKERY", "面包房"), ("COFFEE", "咖啡馆"), ("MILL", "磨坊"),
    ("PRESERVES", "罐头铺"), ("ICE HOUSE", "制冰铺"),
    ("TAILOR", "裁缝铺"), ("COBBLER", "鞋匠铺"), ("BARBER", "理发店"),
    ("CLOCKS", "钟表铺"), ("OPTICS", "眼镜店"),
    ("CYCLES", "自行车行"), ("TIRES", "轮胎铺"), ("BATTERIES", "蓄电站"),
    ("WELDING", "焊接铺"), ("TOOLS", "工具铺"),
    ("POTTERY", "陶艺坊"), ("LOOM", "织布坊"), ("CARPENTRY", "木工坊"),
    ("PAINT", "涂料铺"), ("GLASS", "玻璃工坊"),
    ("POST", "邮政所"), ("PRINT", "印刷铺"), ("MAPS", "测绘室"),
    ("PHOTO", "照相馆"), ("NEWS", "报刊亭"),
    ("PIANOS", "钢琴房"), ("RECORDS", "唱片行"), ("CINEMA", "放映室"),
    ("BOXING", "拳击馆"), ("FITNESS", "健身房"),
    ("DENTAL", "牙科诊所"), ("VET", "兽医站"), ("BATHS", "浴室"),
    ("CLASSROOM", "社区教室"), ("CHAPEL", "祈祷室"),
    ("HONEY", "蜂蜜工坊"), ("COMPOST", "堆肥站"), ("PUMPS", "泵机房"),
    ("WEATHER", "气象站"), ("SOLAR", "太阳能维修站"),
)
NAMES, ZH = zip(*_USES)

COOL = frozenset((0, 2, 8, 9, 14, 19, 22, 23, 29, 32, 33, 40, 41, 42, 47, 48, 49))


# Both workstations use the _Bay frame. Keep fixed fittings within 1.65 m
# of centre and 2.6 m of the partition so even narrow units retain an aisle.
def _counter(p, mat="wood"):
    p.fitted(mat, 0,0, 2.86,1.04,.84)
    p.box("steel", 0,-.54,.88, 2.98,1.1,.08)


def _bench(p):
    p.box("wood", 0,-1.03,.45, 2.74,.62,.12)
    p.box("olive", 0,-.76,.81, 2.74,.13,.7, (9,0,0))
    for x in (-1,1):
        p.box("rust", x,-1.03,.2, .11,.55,.4)


def _screen(p, x, y, z, w, h):
    p.box("dark", x,y,z, w,.16,h)
    p.panel("ink", x,y-.09,z, w*.91,h*.87)
    for i in range(4):
        p.panel("frost" if i==0 else "painted", x-w*.13,y-.1,z+h*(.26-.14*i),
                w*(.47-.07*(i%3)),.031)


def _ledger(p):
    _counter(p,"painted")
    _screen(p,.61,-.34,1.23,.93,.62)
    p.mat("paper",-.53,-.64,.929,.63,.51)
    p.box("wood",-.69,-.51,.95,.35,.028,.028,(0,0,-19))


def _crates(p):
    for i,(x,y,z) in enumerate(((-.86,-.65,0),(.35,-.67,0),(-.61,-.65,.81),(.74,-1.68,0))):
        p.box("wood" if i!=1 else "olive",x,y,z+.405,1.19,.93,.81)
        p.panel("paper",x,y-.471,z+.45,.41,.23)
        for a in (-.43,.43):
            p.panel("steel",x+a,y-.475,z+.405,.07,.81)


def _drawers(p):
    p.fitted("olive",0,0,2.65,.6,1.98)
    for i in range(3):
        for j in range(4):
            x,z = (i-1)*.86,.27+.48*j
            p.panel("steel" if i!=1 else "painted",x,-.608,z,.82,.44)
            p.panel("brass",x,-.62,z+.08,.24,.066)


def _rack(p):
    for x in (-1.43,1.43):
        p.box("steel",x,-.4,1.05,.08,.79,2.1)
    for j in range(3):
        z = .15+.68*j
        p.box("wood",0,-.4,z,2.8,.79,.09)
        for k in range(3-j%2):
            p.box(("olive","canvas","rust")[(k+j)%3],.86*(k-1),-.4,z+.26,.74,.63,.43)


def _bakery(p, q):
    p.fitted("rust",0,0,2.76,1.42,2.15)
    p.box("steel",0,-.57,2.43,.75,.61,.56)
    for z in (.71,1.52):
        p.panel("ink",0,-1.43,z,2.34,.57)
        p.panel("warm",0,-1.44,z-.18,2.1,.045)
        p.box("steel",0,-1.59,z-.3,2.37,.41,.06)
    _counter(q)
    for i in range(6):
        q.box("ochre",.41*(i-2.5),-.54,1.04,.32,.78,.24,(0,0,7))


def _coffee(p, q):
    _counter(p,"rust")
    p.box("oxblood",-.3,-.44,1.32,1.48,.66,.8)
    p.panel("ink",-.3,-.78,1.23,1.29,.45)
    for x in (-.65,.05):
        p.dial("paper",x,-.8,1.6,.092)
        p.box("brass",x,-.85,1.39,.18,.19,.12)
        p.drum("ceramic",x,-.9,.92,1.12,.107)
    p.drum("brass",.89,-.47,.92,1.83,.26)
    _bench(q)
    q.drum("steel",0,-2.01,0,.68,.1)
    q.drum("wood",0,-2.01,.68,.75,.58)


def _mill(p, q):
    p.drum("concrete",0,-1,0,.85,.88)
    p.drum("shale",0,-1,.87,1.19,.91)
    p.drum("rust",0,-1,1.19,2.04,.14)
    p.beam("wood",(0,-1,1.62),(1.43,-1.37,1.62),.14)
    p.box("wood",0,-1,2.17,1.23,1.21,.42)
    _crates(q)


def _preserves(p, q):
    _counter(p)
    for x in (-.96,0,.96):
        p.drum("steel",x,-.5,.92,1.74,.39)
        p.drum("dark",x,-.5,1.74,1.81,.42)
        p.panel("old_paint",x,-.9,1.4,.35,.21)
    _rack(q)


def _ice(p, q):
    p.fitted("enamel",0,0,2.94,.95,2.23)
    for x in (-.94,0,.94):
        p.panel("painted",x,-.962,1.17,.89,1.79)
        p.box("steel",x+.29,-1.01,1.24,.065,.11,.59)
    q.fitted("zinc",0,0,2.8,1.32,1.03)
    q.box("ceramic",0,-.95,1.11,2.84,.83,.14,(12,0,0))
    for i in range(5):
        q.panel("dark",-.95+.12*i,-1.33,.42,.055,.39)


def _tailor(p, q):
    _counter(p)
    p.box("dark",.34,-.51,1.28,.29,.57,.72)
    p.box("dark",-.07,-.51,1.56,1.06,.42,.24)
    p.box("steel",-.52,-.52,1.24,.031,.03,.61)
    p.dial("brass",.34,-.81,1.34,.19)
    p.mat("oxblood",-.72,-.62,.93,.87,.85)
    q.box("steel",0,-.29,2.13,2.84,.58,.065)
    for i in range(5):
        q.box(("olive","canvas","painted")[i%3],.55*(i-2),-.47,1.47,.48,.14,1.32,(0,0,-17))


def _cobbler(p, q):
    p.fitted("wood",0,0,2.83,.49,1.96)
    for z in (.2,.76,1.32):
        p.panel("soot",0,-.505,z+.23,2.65,.47)
        for i in range(5):
            p.box("rust" if i%2 else "wood",.51*(i-2),-.57,z+.13,.25,.43,.24,(0,0,-16))
    _counter(q)
    q.box("rubber",0,-.61,1.15,.71,.29,.46)
    q.box("steel",-.32,-.51,1.42,.12,.16,.63)


def _barber(p, q):
    p.box("brass",0,-.07,1.55,1.81,.14,1.77)
    p.panel("zinc",0,-.15,1.55,1.69,1.65)
    p.drum("steel",0,-1.57,0,.51,.22)
    p.box("oxblood",0,-1.57,.58,.79,.81,.16)
    p.box("oxblood",0,-1.96,1,.78,.18,.89,(-9,0,0))
    for x in (-.42,.42):
        p.box("wood",x,-1.6,.76,.12,.78,.35)
    _bench(q)


def _clocks(p, q):
    for i in range(3):
        x = (i-1)*1.02
        p.fitted("wood",x,0,.93,.43,2.26)
        p.dial("paper",x,-.44,1.77,.38)
        for a,b in ((.14*i-.16,.26),(.19,-.08*i)):
            p.beam("dark",(x,-.45,1.77),(x+a,-.45,1.77+b),.029)
        p.panel("ink",x,-.44,.77,.58,1.12)
        p.panel("brass",x,-.45,.93,.04,.76)
        p.dial("brass",x,-.46,.51,.17)
    _drawers(q)


def _optics(p, q):
    _counter(p,"ceramic")
    for i in range(4):
        for j in (-1,1):
            x = .69*(i-1.5)+j*.132
            p.dial("brass",x,-.05,1.63,.13)
            p.dial("ink",x,-.061,1.63,.11)
    p.panel("steel",0,-.033,1.65,2.84,.045)
    _bench(q)


def _cycles(p, q):
    # Two rims and the sloping diamond frame on the repair stand.
    for x in (-.79,.79):
        p.dial("rubber",x,-.47,1,.52)
        p.dial("zinc",x,-.48,1,.44)
    for a,b in (((-.79,1),(-.38,1.59)),((-.38,1.59),(.53,1.61)),
                ((.53,1.61),(.79,1)),((.53,1.61),(0,.87)),
                ((0,.87),(-.79,1)),((0,.87),(-.38,1.59))):
        p.beam("painted",(a[0],-.51,a[1]),(b[0],-.51,b[1]),.063)
    p.box("dark",-.38,-.5,1.65,.45,.18,.09)
    p.box("rust",0,-.42,.47,.15,.24,.94)
    p.box("steel",.51,-.39,1.77,.087,.15,.47)
    _rack(q)


def _tires(p, q):
    for i in range(2):
        for j in range(3+i):
            p.drum("rubber",i*1.29-.65,-.76,j*.39,j*.39+.37,.62)
    _counter(q,"steel")
    q.dial("rubber",0,-.12,1.63,.71)
    q.dial("zinc",0,-.14,1.63,.4)
    q.dial("ink",0,-.15,1.63,.14)


def _batteries(p, q):
    for j in range(2):
        z = j*.94
        p.fitted("steel",0,z,3.11,.88,.14)
        for i in range(4):
            x = .74*(i-1.5)
            p.box("olive",x,-.48,z+.47,.64,.63,.66)
            p.panel("ochre",x,-.81,z+.47,.3,.13)
            p.box("oxblood",x-.18,-.49,z+.87,.11,.12,.14)
    _ledger(q)


def _welding(p, q):
    for x,m in ((-.39,"oxblood"),(.39,"painted")):
        p.drum(m,x,-.56,0,1.58,.33)
        p.drum("brass",x,-.56,1.58,1.92,.083)
        p.dial("paper",x,-.68,1.8,.113)
        p.beam("rubber",(x,-.55,1.82),(x*2.7,-1.4,.24),.043)
    _counter(q,"steel")
    q.box("dark",-.67,-.49,1.2,.44,.48,.56)
    q.panel("ink",-.67,-.74,1.28,.34,.16)
    q.beam("rust",(.09,-.94,.97),(1.25,-.36,.97),.1)


def _tools(p, q):
    p.fitted("olive",0,.57,2.84,.27,1.56)
    for i in range(7):
        x=.37*(i-3)
        p.box("wood",x,-.32,1.31,.063,.076,.64+.11*(i%3))
        p.box("steel",x,-.32,1.65+.055*(i%3),.29,.1,.13)
    _drawers(q)


def _pottery(p, q):
    p.drum("rust",0,-1.16,0,.62,.38)
    p.drum("wood",0,-1.16,.62,.71,.58)
    for z,r,h in ((.71,.22,.12),(.83,.32,.3),(1.13,.18,.21),(1.34,.23,.07)):
        p.drum("ochre",0,-1.16,z,z+h,r)
    p.drum("soot",0,-1.16,1.41,1.419,.17)
    q.fitted("concrete",0,0,2.23,1.48,2.03)
    q.panel("rust",0,-1.49,.98,1.5,1.33)
    q.panel("ink",0,-1.51,.81,1.24,.76)
    q.panel("warm",0,-1.52,.45,1.16,.04)


def _loom(p, q):
    for x in (-1.29,1.29):
        p.box("wood",x,-1,1.14,.17,.22,2.28)
    for z in (.62,2.17):
        p.box("wood",0,-1,z,2.77,.23,.17)
    p.panel("canvas",0,-1,.99,2.31,.66)
    for i in range(13):
        p.panel("oxblood" if i%3==0 else "paper",.17*(i-6),-1.02,1.59,.038,1.14)
    _bench(q)


def _carpentry(p, q):
    _counter(p)
    p.box("steel",0,-.6,1.02,.56,.51,.2)
    p.dial("zinc",0,-.73,1.21,.36)
    p.dial("dark",0,-.74,1.21,.064)
    for i in range(7):
        q.box("wood" if i%2 else "canvas",.39*(i-3),-.49,1.12,.34,.16,2.32,(13,0,0))


def _paint(p, q):
    _counter(p,"painted")
    for i,m in enumerate(("rust","olive","ochre","painted","oxblood")):
        x=.51*(i-2)
        p.panel(m,x,-.021,1.95,.47,.58)
        p.drum("zinc",x,-.54,.92,1.41,.22)
        p.drum(m,x,-.54,1.41,1.44,.19)
    _crates(q)


def _glass(p, q):
    for x in (-1.14,1.14):
        p.beam("steel",(x,-1.46,.01),(x,-.39,2.22),.11)
        p.beam("steel",(x,-.39,2.22),(x,-.19,.01),.11)
    for i in range(4):
        p.box(("steel","zinc","painted","patina")[i],-.09*i,-1-.117*i,1.06-.09*i,
              2.68-.27*i,.062,2.24-.21*i,(-25,0,0))
    _counter(q)


def _post(p, q):
    p.fitted("wood",0,0,3.07,.56,2.19)
    for i in range(7):
        for j in range(4):
            x,z = .42*(i-3),.42+.47*j
            p.panel("ink" if (i+j)%4==0 else "painted",x,-.57,z,.39,.43)
            p.panel("paper",x,-.581,z+.08,.24,.051)
    _ledger(q)


def _print(p, q):
    _counter(p,"steel")
    for x in (-.89,.89):
        p.box("dark",x,-.5,1.47,.22,.79,1.1)
    p.box("rust",0,-.5,2.04,2.11,.84,.27)
    p.box("dark",0,-.5,1.71,.26,.37,.45)
    p.box("steel",0,-.5,1.43,1.64,.91,.19)
    p.mat("paper",0,-.57,.93,1.26,.77)
    _drawers(q)


def _maps(p, q):
    p.fitted("wood",0,.31,3,.21,1.87)
    p.panel("paper",0,-.22,1.25,2.84,1.64)
    for i in range(6):
        p.panel("olive",.45*(i-2.5),-.23,1.25,.031,1.61)
        p.panel("steel",0,-.24,.57+.27*i,2.82,.028)
    p.beam("oxblood",(-1.34,-.26,1.86),(1.27,-.26,.59),.06)
    _counter(q)
    for i in range(4):
        q.box("canvas",0,-.89,.98+.12*i,1.74,.26,.12,(0,0,i*5))


def _photo(p, q):
    for x,y in ((-1,-1.74),(1,-1.74),(0,-.46)):
        p.beam("steel",(x,y,.01),(0,-1.24,1.28),.083)
    p.box("wood",0,-1.24,1.57,.69,.58,.58)
    p.box("dark",0,-1.61,1.56,.47,.27,.43)
    p.dial("brass",0,-1.76,1.56,.18)
    p.dial("ink",0,-1.77,1.56,.136)
    q.fitted("canvas",0,0,2.95,.14,2.51)
    q.box("wood",0,-.98,.26,.72,.72,.52)


def _news(p, q):
    p.fitted("wood",0,0,2.82,.52,1.85)
    for i in range(6):
        for j in range(3):
            x,z=.45*(i-2.5),.4+.55*j
            p.panel("paper" if i%3 else "canvas",x,-.54,z,.41,.51)
            p.panel("ink" if j%2 else "rust",x,-.56,z+.15,.37,.091)
    _bench(q)


def _piano(p, q):
    p.fitted("wood",0,0,2.47,.58,1.53)
    p.box("dark",0,-.76,.76,2.47,.58,.19)
    p.mat("paper",0,-.85,.86,2.23,.33)
    for i in range(22):
        if i%7 not in (2,6):
            p.box("ink",.1*(i-10),-.79,.89,.053,.21,.059)
    p.box("wood",0,-1.49,.24,1.32,.43,.48)
    _bench(q)


def _records(p, q):
    _counter(p)
    for x in (-.75,.75):
        p.dial("ink",x,-.05,1.79,.55)
        p.dial("oxblood",x,-.06,1.79,.16)
        p.drum("dark",x,-.51,.92,.98,.45)
        p.drum("paper",x,-.51,.98,.991,.13)
    _drawers(q)


def _cinema(p, q):
    p.fitted("dark",0,.45,3.13,.12,1.92)
    p.panel("canvas",0,-.14,1.42,2.96,1.68)
    _counter(q)
    q.box("dark",0,-.56,1.22,1.14,.61,.6)
    for x in (-.45,.45):
        q.dial("steel",x,-.69,1.84,.43)
        q.dial("ink",x,-.71,1.84,.14)
    q.box("brass",.72,-.56,1.31,.34,.25,.25)


def _boxing(p, q):
    p.box("steel",0,-.68,2.49,.11,1.36,.09)
    p.box("rust",0,-1.26,2.27,.048,.05,.4)
    p.drum("oxblood",0,-1.26,.59,2.09,.34)
    p.drum("dark",0,-1.26,.53,.59,.34)
    p.mat("canvas",0,-1.23,.01,2.37,2.32)
    _bench(q)


def _fitness(p, q):
    p.box("olive",0,-1.28,.27,.56,2.13,.54)
    p.box("steel",0,-.75,1.23,2.67,.068,.068)
    for x in (-.74,.74):
        p.box("steel",x,-.75,.62,.11,.11,1.24)
        p.box("rubber",x*1.47,-.75,1.23,.21,.51,.51)
    _rack(q)


def _dental(p, q):
    p.box("steel",0,-1.36,.33,.62,.75,.66)
    p.box("patina",0,-1.36,.75,.81,1.24,.23)
    p.box("patina",0,-.58,1.17,.81,.21,1.19,(31,0,0))
    p.box("enamel",.95,-.93,1.1,.11,.11,2.2)
    p.beam("zinc",(.95,-.93,2.2),(.14,-1.46,2.16),.09)
    p.drum("warm",.14,-1.46,2.04,2.17,.27)
    _drawers(q)


def _vet(p, q):
    p.fitted("steel",0,0,2.94,.99,1.97)
    for x in (-.71,.71):
        for z in (.52,1.46):
            p.panel("ink",x,-1,z,1.29,.83)
            for i in range(7):
                p.panel("zinc",x+.17*(i-3),-1.01,z,.031,.83)
    _counter(q,"ceramic")


def _baths(p, q):
    p.fitted("ceramic",0,0,2.67,1.23,.68)
    p.mat("ink",0,-.63,.69,2.39,.93)
    p.box("brass",-.97,-.14,1.57,.074,.074,1.87)
    p.box("brass",-.97,-.39,2.48,.091,.61,.085)
    p.drum("zinc",-.97,-.68,2.33,2.46,.21)
    _bench(q)


def _classroom(p, q):
    p.fitted("wood",0,.72,3.08,.17,1.57)
    p.panel("olive",0,-.18,1.51,2.92,1.42)
    for i in range(5):
        p.panel("paper",-.43,-.19,1.96-.22*i,1.34+.17*(i%3),.029)
    _bench(q)
    q.box("wood",0,-1.83,.77,2.64,.65,.08)
    for x in (-.94,.94):
        q.box("steel",x,-1.83,.37,.14,.56,.74)


def _chapel(p, q):
    p.fitted("wood",0,0,2.56,.73,.84)
    p.box("brass",0,-.09,1.78,.14,.14,1.47)
    p.box("brass",0,-.13,2.03,.94,.11,.14)
    for x in (-.94,-.67,.67,.94):
        p.box("paper",x,-.5,1.01,.08,.08,.34)
        p.box("warm",x,-.5,1.21,.025,.025,.06)
    _bench(q)


def _honey(p, q):
    for i in range(3):
        x=.93*(i-1)
        for j in range(3+(i%2)):
            p.box("ochre" if j%2 else "wood",x,-.44,.19+.38*j,.82,.8,.37)
            p.panel("ink",x,-.85,.19+.38*j,.31,.07)
    _counter(q)
    q.drum("brass",0,-.54,.92,1.79,.47)
    q.box("rust",0,-.56,1.87,1.34,.09,.16)


def _compost(p, q):
    for x in (-.73,.73):
        p.fitted("olive",x,0,1.32,1.33,1.34)
        p.mat("soot",x,-.67,1.36,1.13,1.17)
        p.beam("wood",(x,-.67,1.35),(x+.41,-.36,2.25),.063)
        for i in range(3):
            p.panel("rust",x,-1.34,.24+i*.38,1.32,.078)
    _crates(q)


def _pumps(p, q):
    for x in (-.81,.81):
        p.box("steel",x,-.79,.24,1.26,1.24,.48)
        p.box("painted",x,-.89,.94,1.04,.83,.93)
        p.dial("rust",x,-1.32,.94,.42)
        p.dial("steel",x,-1.33,.94,.24)
        p.box("patina",x,-.56,1.83,.24,.24,1.13)
    p.box("patina",0,-.56,2.38,2.71,.25,.25)
    _ledger(q)


def _weather(p, q):
    _counter(p,"dark")
    for i in range(3):
        x=.91*(i-1)
        p.dial("brass",x,-.054,1.83,.41)
        p.dial("paper",x,-.063,1.83,.36)
        p.beam("dark",(x,-.075,1.83),(x+.17*(i-1),-.075,2.04),.029)
    _ledger(q)


def _solar(p, q):
    p.fitted("steel",0,.31,3.13,.17,1.97)
    for i in range(7):
        for j in range(4):
            p.panel("ink" if (i,j)!=(4,2) else "painted",
                    .43*(i-3),-.18,.61+.46*j,.41,.43)
    _counter(q,"steel")
    for x in (-.58,.58):
        q.box("olive",x,-.51,1.22,.89,.73,.6)
        q.panel("frost",x,-.89,1.27,.51,.09)


PLANS = (
    _bakery, _coffee, _mill, _preserves, _ice,
    _tailor, _cobbler, _barber, _clocks, _optics,
    _cycles, _tires, _batteries, _welding, _tools,
    _pottery, _loom, _carpentry, _paint, _glass,
    _post, _print, _maps, _photo, _news,
    _piano, _records, _cinema, _boxing, _fitness,
    _dental, _vet, _baths, _classroom, _chapel,
    _honey, _compost, _pumps, _weather, _solar,
)
