# visages_forme.py : la forme d'une tête, d'après une image de référence à trois vues (face, trois quarts, profil gauche).
#   visages_forme.py corres <image de face> <points.npy> <P.npz>    relie les 478 points de FaceMesh aux sommets du corps (une fois pour toutes)
#   visages_forme.py <orque|mage|soldat|magicienne|gobelin|sol-soldat|sol-pretre|sol-archere|nor-guerrier|nor-archere|nor-voyante> [dossier des points]   calcule visages/<nom>.npz : déplacement de chaque sommet, place dans l'image de face et de profil
# Les points de face viennent de FaceMesh (hors de Blender) ; les profondeurs, d'une vingtaine de points relevés sur le profil.
import sys,os; os.environ['PORTRAIT']='1'; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from troupe import *; from orques import VISAGE_ORQUE,CARRURE_ORQUE; from scipy.interpolate import RBFInterpolator; from visages_mesures import PROFIL; from visages import _dedans; from mathutils.bvhtree import BVHTree
D=f'{S}/visages/'
# profil : (x, z) du contour au milieu du visage, du front au menton ; crâne : son contour, sous les cheveux ; cote : profondeur (x du profil) de points FaceMesh du côté gauche ;
# oreille : (repère, face (x,z), profil (x,z)) ; larg : demi-largeur du crâne de face, par hauteur ; zz : hauteurs du profil -> hauteurs de face (les vues d'une image ne tombent jamais tout à fait d'accord)
REF={'orque':dict(ech=.000445,milieu=314,oeil=(317,1489),zz=((100,105),(227,235),(290,288),(328,317),(400,394),(500,492),(667,657),(700,690)),
  profil=((1443,225),(1425,250),(1408,270),(1400,300),(1405,322),(1402,334),(1388,355),(1378,375),(1368,398),(1372,418),(1392,437),(1385,450),(1375,470),(1371,485),(1378,497),(1360,503),(1354,518),(1358,540),(1357,558),(1342,580),(1333,605),(1334,630),(1350,655)),
  crane=((1443,222),(1462,196),(1486,174),(1522,138),(1560,110),(1600,88),(1660,72),(1720,72),(1782,90),(1836,130),(1884,184),(1914,250),(1925,320),(1920,400),(1908,480),(1897,540)),centre=(1650,330),
  larg=((105,113),(130,147),(160,167),(200,183),(240,190),(280,193)),
  cote={473:1463,263:1492,386:1464,374:1467,362:1468,446:1510,330:1474,280:1474,425:1468,411:1500,352:1600,358:1440,291:1420,334:1415,300:1470,276:1455,336:1403,454:1680,323:1676,361:1668,288:1658,397:1640,365:1590,379:1530,378:1470,400:1420,377:1385,356:1675,389:1640,251:1600,284:1560,332:1520,297:1482,338:1455},
  nez=(59,388,1416,1452),bouche=(78,499,1420),iris=86,cornee=1471,rayon=33,paupiere=(((53,322),(60,316),(72.5,308),(86,303.5),(99,305),(107.5,309),(115,318)),((53,322),(58.5,323.5),(69,326),(83,327),(95,326),(106,323),(115,318))),cou=((500,None,None,1893),(545,204,1760,1890),(590,210,1760,1892),(640,None,None,1903),(700,None,None,1925)),
  oreille=(('pointe',(557,235),(1818,227)),('dos1',(553,298),(1800,300)),('dos2',(537,362),(1775,365)),('lobe',(515,436),(1700,440)),('haut',(505,292),(1690,300)),('bord',(522,268),(1750,268)),('tragus',(503,355),(1690,360)))),
 'mage':dict(ech=.00052,milieu=295,nez=(38,345,1335,1357),iris=66.5,cornee=1366,rayon=27,paupiere=(((32,263),(42,255),(54,250),(67,248),(80,250),(90,256),(98,264)),((32,263),(44,268),(56,271),(68,272),(80,270),(90,267),(98,264))),oeil=(259,1391),zz=((40,40),(225,222),(260,259),(350,350),(428,424),(640,636)),
  profil=((1418,82),(1395,100),(1370,130),(1350,160),(1340,190),(1328,210),(1322,235),(1324,250),(1305,275),(1292,300),(1283,325),(1272,350),(1275,368),(1300,377),(1322,384),(1325,415),(1324,424),(1330,428),(1325,436),(1333,446),(1345,460),(1337,490),(1342,512)),
  crane=((1418,82),(1450,64),(1500,50),(1560,45),(1620,51),(1680,80),(1722,130),(1745,190),(1752,250),(1745,320),(1715,390),(1690,440)),centre=(1560,260),larg=((80,105),(120,132),(170,143),(220,146)),
  cote={473:1364,263:1413,386:1368,374:1370,362:1374,446:1425,330:1380,280:1385,425:1365,411:1400,352:1490,358:1350,291:1365,334:1345,300:1390,276:1375,336:1332,454:1535,323:1525,361:1510,288:1490,397:1465,365:1430,379:1400,378:1380,400:1365,377:1355,356:1525,389:1490,251:1455,284:1425,332:1395,297:1375,338:1358},
  cou=((480,None,None,1697),(520,104,1600,1702),(580,None,None,1712)),oreille=(('pointe',(478,268),(1600,254)),('dos1',(485,300),(1632,290)),('dos2',(476,350),(1612,345)),('lobe',(448,390),(1560,390)),('haut',(445,285),(1558,275)),('bord',(465,271),(1575,258)),('tragus',(440,325),(1545,330)))),
 # les trois suivants : la profondeur de chaque point vient de la vue de trois quarts (visages_points.py)
 'soldat':dict(ech=.00042,milieu=347,nez=(52,408,1455,1475),bouche=(70,492,1483),iris=82.5,cornee=1493,rayon=33,oeil=(304.5,1526),zz=((100,100),(262,265),(310,304.5),(434,430),(492,489),(626,634)),profil=PROFIL['soldat'],
  paupiere=(((44,312),(53,304),(63,298),(73,294),(83,293),(93,295),(103,299),(113,308)),((44,312),(55,313),(65,314),(75,315),(85,315),(95,313),(105,311),(113,308))),
  crane=((1487,150),(1500,128),(1525,100),(1560,78),(1610,58),(1670,45),(1740,42),(1810,52),(1870,78),(1920,115),(1955,165),(1972,215),(1975,265),(1965,320),(1945,380),(1925,430),(1915,480)),centre=(1730,250),larg=((75,140),(105,168),(150,188),(200,196),(250,199)),
  cou=((480,None,None,1918),(540,None,None,1923),(580,172,1800,1930),(625,174,1800,1945)),oreille=(('pointe',(560,310),(1783,295)),('dos1',(573,352),(1830,342)),('dos2',(566,402),(1812,394)),('lobe',(537,458),(1750,452)),('haut',(535,335),(1722,330)),('bord',(548,318),(1745,306)),('tragus',(535,395),(1732,385)))),
 'magicienne':dict(ech=.00041,milieu=332,nez=(40,412,1467,1485),bouche=(63,491,1506),iris=80,cornee=1503,rayon=33,oeil=(312,1536),zz=((150,150),(268,270),(310,312),(432,433),(489,490),(593,595)),profil=PROFIL['magicienne'],
  paupiere=(((40,323),(48,315),(58,306),(68,300),(80,298),(90,300),(100,305),(111,315)),((40,323),(50,323),(60,324),(70,325),(80,326),(90,324),(100,322),(111,315))),
  crane=((1478,150),(1490,130),(1515,100),(1555,70),(1610,47),(1670,36),(1730,33),(1800,42),(1860,68),(1905,108),(1935,160),(1950,215),(1950,270),(1938,330),(1915,390),(1890,440),(1875,480)),centre=(1710,250),larg=((60,118),(100,158),(150,178),(200,188),(250,190)),
  cou=((500,None,None,1850),(545,None,None,1860),(575,121,1755,1866),(620,None,None,1878)),oreille=(('pointe',(530,293),(1763,288)),('dos1',(538,335),(1806,332)),('dos2',(530,385),(1795,378)),('lobe',(493,435),(1733,434)),('haut',(503,335),(1722,330)),('bord',(515,305),(1735,302)),('tragus',(498,385),(1716,370)))),
 # les Solariens : un soldat au crâne ras, un vieux prêtre, une archère aux cheveux tirés (leur volume est sculpté avec le crâne, le chignon est posé à part)
 'sol-soldat':dict(ech=.00037,gorge=((655,1462),(690,1467)),milieu=291,nez=(57,412,1314,1333),bouche=(79,506,1341),iris=94,cornee=1357,rayon=37.5,oeil=(291,1394),zz=((100,100),(290,291),(433,436),(500,503),(640,641)),profil=PROFIL['sol-soldat'],
  paupiere=(((49,302),(54,295),(64,287.5),(74,282),(84,279.5),(94,279),(104,280.5),(114,284),(124,290),(133,297)),((49,302),(59,304),(69,304.5),(79,306.5),(89,308.5),(99,309),(109,308),(119,305.5),(127,302),(133,297))),
  crane=((1351,150),(1361,130),(1370,115),(1393,85),(1431,55),(1458,40),(1497,25),(1571,10),(1625,6),(1678,10),(1767,40),(1810,70),(1840,100),(1862,130),(1878,160),(1890,190),(1899,220),(1903,250),(1904,280),(1901,310),(1895,340),(1884,370),(1869,400),(1849,430),(1837,460),(1826,490)),centre=(1626,250),larg=((70,157),(110,190),(150,208),(190,216),(250,218)),
  cou=((490,None,None,1826),(550,None,None,1816),(590,183,1668,1814),(640,183,1668,1815)),oreille=(('pointe',(531,288),(1657,273)),('dos1',(551,341),(1706,336)),('dos2',(543,397),(1694,389)),('lobe',(497,459),(1616,453)),('haut',(504,345),(1610,341)),('bord',(507,315),(1625,302)),('tragus',(495,393),(1601,389)))),
 'sol-pretre':dict(ech=.00038,gorge=((628,1450),(655,1480),(690,1488)),milieu=292,nez=(59,398,1322,1348),bouche=(79,491,1376),iris=93,cornee=1377,rayon=36.6,oeil=(270.5,1413.6),zz=((40,40),(268,270.5),(434,434),(490,492),(618,621)),profil=PROFIL['sol-pretre'],
  paupiere=(((48.5,280),(58.5,271),(68.5,265.5),(78.5,261.5),(88.5,259.5),(98.5,259.5),(108.5,262),(118.5,268),(130.5,278)),((48.5,280),(58.5,282),(68.5,283),(78.5,285.5),(88.5,287),(98.5,288),(108.5,287),(118.5,284.5),(130.5,278))),
  crane=((1374,145),(1380,130),(1388,115),(1410,85),(1448,55),(1474,40),(1509,25),(1576,10),(1630,6),(1684,10),(1767,40),(1811,70),(1839,100),(1858,130),(1873,160),(1885,190),(1895,220),(1900,250),(1900,280),(1894,310),(1883,340),(1863,370),(1846,400),(1830,430),(1812,460)),centre=(1640,250),larg=((70,149),(110,179),(150,196),(200,206),(250,207)),
  cou=((490,None,None,1799),(535,None,None,1791),(590,154,1655,1797),(640,152,1660,1807)),oreille=(('pointe',(523,280),(1673,271)),('dos1',(545,332),(1726,337)),('dos2',(536,389),(1715,393)),('lobe',(484,467),(1633,465)),('haut',(494,341),(1618,335)),('bord',(503,310),(1638,302)),('tragus',(488,393),(1603,393)))),
 'sol-archere':dict(ech=.000345,bas=(.150,.100),gorge=((690,1470),(725,1480)),milieu=302,nez=(50,476,1291,1310),bouche=(71,560,1327),iris=92,cornee=1326,rayon=39,oeil=(356,1365),zz=((130,130),(356,356),(493,494),(555,557),(672,678)),profil=PROFIL['sol-archere'],
  paupiere=(((46.5,370),(55.5,362),(65.5,355.5),(75.5,351),(85.5,348.5),(95.5,348),(105.5,349),(115.5,351.5),(125.5,356),(133.5,361)),((46.5,370),(55.5,372),(65.5,372.5),(75.5,374),(85.5,375.5),(95.5,376),(105.5,375),(115.5,372),(125.5,367),(133.5,361))),
  crane=((1316,145),(1321,130),(1334,100),(1373,70),(1395,55),(1427,40),(1466,25),(1546,10),(1592,10),(1720,40),(1763,70),(1792,100),(1817,130),(1835,160),(1852,190),(1865,220),(1877,250),(1884,280),(1881,310),(1875,345),(1862,385),(1838,430),(1808,475),(1778,520),(1755,560)),centre=(1614,300),larg=((70,162),(110,191),(150,216),(200,230),(250,236),(300,236)),
  cou=((600,None,None,1738),(640,140,1620,1739),(690,140,1625,1745)),oreille=(('pointe',(532,339),(1639,335)),('dos1',(548,384),(1685,389)),('dos2',(540,432),(1675,441)),('lobe',(491,507),(1596,506)),('haut',(505,389),(1594,385)),('bord',(516,363),(1607,362)),('tragus',(497,441),(1579,441)))),
 # les Nordiques : un guerrier aux tempes rasées, une archère aux nattes plaquées, une vieille voyante
 'nor-guerrier':dict(ech=.0005,bas=(.170,.120),gorge=((560,1776),(600,1780)),milieu=368,nez=(42,308,1676,1692),bouche=(51,380.5,1692),iris=69,cornee=1709,rayon=27.5,oeil=(229,1736.5),zz=((100,97),(205,202),(233,229),(333,327),(381,379),(475,473)),profil=PROFIL['nor-guerrier'],
  paupiere=(((37,236),(42,229.5),(49,223.5),(57,220),(67,218.5),(77,220.5),(85,225),(92,230),(98,233)),((37,236),(44,238),(52,238.5),(62,239),(72,238.5),(82,236.5),(90,234.5),(98,233))),
  crane=((1689,110),(1697,90),(1709,72),(1730,56),(1760,42),(1800,31),(1850,25),(1900,25),(1950,34),(1990,50),(2020,72),(2045,100),(2063,135),(2072,170),(2077,210),(2077,245),(2072,280),(2062,310),(2050,340),(2041,365)),centre=(1870,200),larg=((70,118),(100,143),(130,157),(160,161),(200,160)),
  cou=((390,None,None,2039),(430,None,None,2046),(490,150,1950,2066),(530,156,1955,2085)),oreille=(('pointe',(537,225),(1927,216)),('dos1',(548,252),(1966,250)),('dos2',(542,300),(1950,302)),('lobe',(524,345),(1900,346)),('haut',(521,258),(1907,260)),('bord',(523,236),(1907,237)),('tragus',(517,297),(1898,297)))),
 'nor-archere':dict(ech=.000406,bas=(.160,.112),gorge=((590,1810),(640,1829),(690,1836)),milieu=403.6,nez=(38,384,1662,1677),bouche=(62,460.5,1698),iris=78.4,cornee=1699,rayon=33,oeil=(285.3,1732),zz=((125,120),(288,285.3),(402,398),(452,453),(563,566)),profil=PROFIL['nor-archere'],
  paupiere=(((41,297),(48,291),(56,284),(64,278),(73,274),(83,272.5),(93,274.5),(101,279),(109,288.5)),((41,297),(51,297.5),(61,298.5),(71,299.5),(81,299.5),(91,297.5),(101,293),(109,288.5))),
  crane=((1682,125),(1690,105),(1700,87),(1716,68),(1740,50),(1775,34),(1820,24),(1870,20),(1920,23),(1970,34),(2015,55),(2050,85),(2080,125),(2100,165),(2109,210),(2110,255),(2102,300),(2085,345),(2062,385),(2035,420),(2012,450)),centre=(1885,220),larg=((50,118),(80,148),(110,165),(150,177),(200,183),(240,183)),
  cou=((500,None,None,2032),(560,128,1935,2046),(600,131,1935,2062)),oreille=(('pointe',(597,267),(1942,259)),('dos1',(606,293),(1980,295)),('dos2',(599,350),(1971,352)),('lobe',(562,413),(1908,406)),('haut',(566,308),(1906,306)),('bord',(575,285),(1912,281)),('tragus',(561,352),(1900,350)))),
 'mor-necro':dict(ech=.000405,bas=(.164,.116),gorge=((590,1719),(640,1727),(690,1747)),milieu=374,nez=(44,387,1577,1597),bouche=(62,469,1617),iris=81.5,cornee=1616,rayon=33.5,oeil=(281,1649.5),zz=((100,98),(138,136),(284,281),(411,410),(470,468),(583,585)),profil=PROFIL['mor-necro'],
  paupiere=(((40.5,289),(48,283.5),(56,278.5),(66,273),(76,270.5),(86,270.3),(96,272.5),(102,276),(107,281),(113,286)),((40.5,289),(50,291),(60,291.5),(70,292.5),(82,293.5),(92,292),(102,289),(113,286))),
  crane=((1615,106),(1622,90),(1634,74),(1655,58),(1690,44),(1735,35),(1790,31),(1845,33),(1900,42),(1955,58),(2000,82),(2035,115),(2056,155),(2067,200),(2069,245),(2063,290),(2050,330),(2030,370),(2012,400)),centre=(1835,235),larg=((65,140),(100,170),(135,188),(170,196),(215,196)),
  cou=((500,None,None,1925),(600,139,1720,1932),(640,161,1727,1948)),oreille=(('pointe',(573,270),(1900,262)),('dos1',(584.5,300),(1938.5,303)),('dos2',(577,360),(1918,360)),('lobe',(543,414),(1855,414)),('haut',(550,313),(1867,303)),('bord',(560,287),(1870,287)),('tragus',(541,347),(1851,345)))),
 # les Atlantes
 'atl-jeune':dict(ech=.000416,bas=(.164,.116),gorge=((595,1626),(640,1643),(690,1662)),milieu=404.7,nez=(46,392,1485,1505),bouche=(62,470,1517),iris=80.5,cornee=1530,rayon=33.8,oeil=(292.2,1564),zz=((100,99),(293,292.2),(410,413),(468,470),(580,585)),profil=PROFIL['atl-jeune'],
  paupiere=(((39,300),(43.4,295.7),(53,289),(66.6,284.5),(80,284),(93,287),(100,290.7),(107.4,295.7)),((39,300),(50,301),(62,303),(75,304.3),(87.4,304),(96,302),(102,299.6),(107.4,295.7))),
  crane=((1512,140),(1522,118),(1538,96),(1562,76),(1600,60),(1650,50),(1710,46),(1770,48),(1830,58),(1885,78),(1930,110),(1958,150),(1972,195),(1976,240),(1972,290),(1960,335),(1942,380),(1925,420)),centre=(1745,240),larg=((65,112),(90,142),(120,164),(150,176),(200,184),(250,184)),
  cou=((500,None,None,1895),(560,147,1790,1907),(600,148,1795,1922)),oreille=(('pointe',(608,294),(1788,278)),('dos1',(612,330),(1835,326)),('dos2',(601,371),(1827,367)),('lobe',(567,419),(1755,421)),('haut',(570,335),(1761,327)),('bord',(588,308),(1766,299)),('tragus',(565,362),(1753,360)))),
 'atl-soldat':dict(ech=.000389,bas=(.170,.120),gorge=((625,1596),(655,1604),(692,1626)),milieu=368.6,nez=(49,402,1472,1490),bouche=(69,485,1499),iris=88.2,cornee=1517,rayon=37,oeil=(290.3,1554),zz=((100,98),(291,290.3),(422,424),(484,486),(614,617)),profil=PROFIL['atl-soldat'],
  paupiere=(((43.5,297.3),(48.3,292.3),(58.5,284.8),(72.8,280.1),(87.3,280),(101,283),(109.2,286.9),(117.4,291.8)),((43.5,297.3),(54.3,297.8),(67.1,299.9),(80.3,301.5),(94.3,301),(103.9,298.9),(110.8,296.1),(117.4,291.8))),
  crane=((1503,128),(1512,108),(1530,86),(1556,66),(1595,46),(1640,33),(1690,26),(1745,25),(1800,32),(1855,48),(1900,72),(1938,106),(1970,150),(1989,200),(1996,250),(1992,300),(1978,350),(1956,395),(1937,430),(1922,470)),centre=(1755,235),larg=((55,140),(80,165),(110,186),(150,200),(200,206),(250,204)),
  cou=((480,None,None,1925),(560,176,1810,1936),(610,177,1815,1946)),oreille=(('pointe',(583.5,288),(1803,270)),('dos1',(598.7,335),(1849,320)),('dos2',(588,385),(1837,373)),('lobe',(552,445),(1761,437)),('haut',(560,341),(1766,327)),('bord',(567,308),(1772,297)),('tragus',(555,370),(1756,365)))),
 'atl-veteran':dict(ech=.000409,bas=(.170,.120),gorge=((625,1602),(655,1611),(694,1628)),milieu=363.4,nez=(52,370,1500,1518),bouche=(61,457,1512),iris=83.9,cornee=1540,rayon=35,oeil=(273.9,1575),zz=((100,100),(271,273.9),(394,393),(453,455),(572,576)),profil=PROFIL['atl-veteran'],
  paupiere=(((43.2,279.5),(48.1,275.3),(58.2,269.1),(71.6,265),(85,264.7),(97.9,267.5),(105.6,271.5),(113.1,276.9)),((43.2,279.5),(53.6,280.9),(65.4,283.3),(78.1,285),(91.4,285),(100.6,283.2),(107,280.8),(113.1,276.9))),
  crane=((1531,118),(1540,100),(1556,82),(1582,64),(1618,48),(1665,37),(1715,32),(1770,33),(1825,42),(1875,60),(1920,88),(1955,125),(1977,170),(1986,215),(1987,260),(1980,310),(1965,355),(1948,395),(1932,430),(1920,465)),centre=(1755,230),larg=((60,135),(85,160),(115,180),(150,192),(200,197),(250,196)),
  cou=((480,None,None,1928),(560,180,1805,1943),(600,181,1810,1957)),oreille=(('pointe',(571,269),(1815.5,257)),('dos1',(587,314),(1860,306)),('dos2',(577,362),(1848,359)),('lobe',(555,419),(1770,421)),('haut',(555,320),(1776,313)),('bord',(560,290),(1784,283)),('tragus',(556,350),(1764,346)))),
 'atl-pretresse':dict(ech=.000392,bas=(.156,.108),gorge=((565,1602),(600,1611),(650,1622)),milieu=401.3,nez=(41,361,1438,1452),bouche=(61,440.5,1470),iris=82.2,cornee=1477,rayon=34.5,oeil=(261.2,1511.5),zz=((100,100),(262,261.2),(381,383),(439,440),(549,549)),profil=PROFIL['atl-pretresse'],
  paupiere=(((43.1,271.7),(47.5,266.7),(56.9,258.9),(69.5,253),(82.6,251.2),(95.4,253.1),(103.2,256.8),(110.7,262.3)),((43.1,271.7),(54.3,271.9),(66,272.8),(78.2,273.3),(90.8,272.1),(99.3,269.7),(105.3,266.7),(110.7,262.3))),
  crane=((1474,100),(1484,84),(1502,66),(1530,50),(1570,37),(1615,30),(1665,28),(1715,31),(1765,41),(1812,60),(1852,90),(1884,128),(1903,170),(1911,215),(1909,260),(1899,305),(1880,350),(1857,390),(1840,420)),centre=(1680,215),larg=((45,118),(75,148),(105,166),(145,178),(190,183),(235,183)),
  cou=((450,None,None,1828),(500,None,None,1832),(540,130,1725,1838),(590,131,1730,1850)),oreille=(('pointe',(598.5,252.5),(1743,247.5)),('dos1',(607,295),(1780.5,292)),('dos2',(596,341),(1768,339)),('lobe',(563,396),(1705.5,394.5)),('haut',(568,301),(1712,297)),('bord',(580,272),(1715,271)),('tragus',(563,328),(1703,326)))),
 'nor-voyante':dict(ech=.000363,bas=(.148,.102),gorge=((590,1744),(640,1765),(690,1777)),milieu=371.5,nez=(46,378,1600,1617),bouche=(70,458,1637),iris=89.6,cornee=1640,rayon=37,oeil=(273.5,1677),zz=((100,92),(138,137),(274,273.5),(400,399),(455,456),(566,573)),profil=PROFIL['nor-voyante'],
  paupiere=(((45.5,283),(53,275.5),(61,268.5),(70,262.5),(80,259.5),(90,259),(100,262),(109,268),(117,275),(122,280)),((45.5,283),(58,282),(68,284),(78,286.5),(88,287.5),(98,286.5),(108,284),(122,280))),
  crane=((1640,100),(1648,86),(1660,70),(1680,50),(1710,32),(1750,18),(1800,9),(1850,5),(1905,8),(1960,20),(2007,42),(2042,72),(2068,110),(2084,155),(2091,205),(2090,255),(2081,305),(2060,355),(2030,400),(1998,440),(1980,470)),centre=(1850,205),larg=((40,130),(80,170),(120,192),(170,205),(220,208)),
  cou=((510,None,None,1979),(580,127,1868,1992),(620,131,1870,2004)),oreille=(('pointe',(592,271),(1912,261)),('dos1',(598,305),(1962,305)),('dos2',(590,365),(1949,365)),('lobe',(542,425),(1870,426)),('haut',(552,315),(1881,313)),('bord',(566,287),(1885,285)),('tragus',(533,368),(1864,362)))),
 'gobelin':dict(ech=.00056,milieu=372,nez=(64,325,1598,1621),bouche=(83,432,1662),iris=86.5,cornee=1645,rayon=30,oeil=(236.5,1675),zz=((50,47),(240,236.5),(433,431),(549,552),(700,705)),
  profil=((1648,100),(1632,125),(1616,145),(1600,160),(1585,180),(1574,200),(1571,213),(1580,225),(1560,240),(1560,376),(1569,390),(1571,410),(1574,418),(1581,430),(1578,440),(1582,450),(1586,465),(1585,478),(1576,490),(1571,505),(1571,520),(1579,535),(1598,549)),
  arete={168:(226,1580),6:(241,1558),197:(262,1532),195:(292,1503),5:(335,1475),4:(380,1459),1:(414,1461),19:(431,1476),94:(398,1510),2:(379,1556)},cotes_nez={351:(24,240,1592),419:(27,265,1566),281:(31,300,1535),275:(26,350,1496),274:(17,398,1482)},
  paupiere=(((46,248),(58,236),(68,226),(78,221),(88,220),(98,221),(108,226),(118,235),(122,242)),((46,248),(58,250),(70,252),(85,254),(100,252),(112,247),(122,242))),
  crane=((1648,100),(1670,72),(1700,48),(1740,28),(1780,17),(1820,13),(1860,14),(1900,24),(1940,40),(1980,62),(2018,92),(2050,130),(2070,170),(2078,215),(2072,255),(2055,290),(2030,315),(2000,335),(1985,348)),centre=(1830,215),larg=((50,118),(75,150),(100,165),(130,180),(155,186)),
  cou=((420,None,None,1951),(470,None,None,1954),(510,113,1850,1965),(550,115,1850,1988)),oreille=(('pointe',(715,47),(2156,45)),('dos1',(668,148),(2068,148)),('dos2',(643,255),(2022,255)),('lobe',(543,380),(1874,383)),('haut',(558,160),(1872,163)),('bord',(613,100),(1995,99)),('tragus',(556,265),(1868,268))))}
KT={'atl-jeune':1.12,'atl-soldat':1.12,'atl-veteran':1.12,'atl-pretresse':1.10,'mor-necro':1.12,'gobelin':1.36,'orque':1.13,'mage':1.12,'soldat':1.12,'magicienne':1.10,'sol-soldat':1.12,'sol-pretre':1.12,'sol-archere':1.10,'nor-guerrier':1.12,'nor-archere':1.10,'nor-voyante':1.10}   # grosseur de la tête du corps qui la portera
import visages_neufs as _n; REF.update(_n.REF); KT.update(_n.KT)
def source(nom,X):
    """la tête de départ : humaine, avec ses oreilles, son nez et son cou ; et le corps auquel la nouvelle tête est destinée"""
    if nom=='orque':
        garde=[(n,k) for n,k in VISAGE_ORQUE if n.startswith(('neck/','ears/','nose/'))]; A=anatomie(1.,.72,.30,details=garde+list(CARRURE_ORQUE)); grossir(A,'head',1.13); [grossir(A,'hand_'+c,1.36) for c in 'lr']; return A,corps_orque(X,ref=False)
    if nom=='gobelin':
        from orques2 import corps_gobelin,OREILLES_G; garde=[(n,k) for n,k in VISAGE_ORQUE if n.startswith('neck/')]; A=anatomie(.34,.26,.30,details=garde+[(n,k*.28) for n,k in CARRURE_ORQUE]+OREILLES_G+[('nose/nose-scale-vert-incr',.6)]); grossir(A,'head',1.36); [grossir(A,'hand_'+c,1.42) for c in 'lr']; return A,corps_gobelin(X,ref=False)
    if nom in('magicienne','sol-archere','nor-archere','nor-voyante','atl-pretresse',*_n.FEMMES): return corps_mage(X,.50,.40,'female',1.10),corps_mage(X,.50,.40,'female',1.10)
    return corps_mage(X),corps_mage(X)
def corres(img,pts,npz):
    from PIL import Image; X=matieres_tenues(); w,h=Image.open(img).size; q=np.load(pts); d=np.load(npz); P,e=d['P'],d['e']; A=corps_mage(X); F=[f for g,f in A['F'] if g=='body']; bv=BVHTree.FromPolygons([V(p) for p in P],F); k=.46*1.2/h; Z=np.full(len(q),-1); Fi=np.zeros((len(q),4),int); Po=np.zeros((len(q),4)); i=A['N'].index('head')
    for j,(x,y,_) in enumerate(q):
        a=np.array([(x-w/2)*k,-1,e[2]-.03-(y-h/2)*k]); r=bv.ray_cast(V(a),V((0,1,0)))
        for _ in range(14):   # au bord du visage, un point tombe parfois à côté : on le ramène vers le milieu
            if r[0] is not None and r[0][1]<e[1]+.115: break
            a[0]*=.975; r=bv.ray_cast(V(a),V((0,1,0)))
        if r[0] is None: continue
        f=F[r[2]]; Z[j]=f[int(np.argmin([np.linalg.norm(P[v]-np.array(r[0])) for v in f]))]
        g=(list(f)+[f[0]])[:4]; c=np.linalg.lstsq(np.r_[P[g].T*100,np.ones((1,4)),np.eye(4)*.02],np.r_[np.array(r[0])*100,1,np.full(4,.005)],rcond=None)[0]; c=np.clip(c,0,1); Fi[j]=g; Po[j]=c/c.sum()   # la place exacte, entre les sommets de la facette
    np.save(D+'corres.npy',Z); np.savez(D+'corres-fin.npz',f=Fi,p=Po); print('corres',(Z>=0).sum(),'points sur',len(Z))
NEZ_={168,6,197,195,5,4,1,19,94,2,122,351,196,419,51,281,45,275,44,274,3,248,131,360,134,363,220,440,115,344,48,278,64,294,98,327,97,326,141,370,242,462,237,457,241,461,218,438,239,459,238,458,20,250,79,309,60,290,99,328,75,305,166,392,59,289,219,439,235,455,240,460,125,354,174,399,236,456,198,420,49,279,102,331,129,358,209,429,126,355,217,437,114,343,188,412,193,417,245,465,128,357,47,277,100,329,203,423,206,426,165,391,167,393,164,37,267,39,269,0,11,12,72,302,38,268}   # le nez de FaceMesh et ce qu'il cache : chez le gobelin, tout y est posé à la main
PAUP={33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246,263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466,*range(468,478)}   # paupières et iris de FaceMesh
BORD={454,323,361,288,356,389,397,352,365}   # le contour du visage : sa place de profil est trop incertaine, on laisse la joue filer d'elle-même vers l'oreille
def forme(nom,ou):
    R=REF[nom]; kt=KT[nom]/1.13 if nom=='gobelin' else 1.; bete=nom in('orque','gobelin'); PR3=np.load(f'{ou}/{nom}-d.npy') if os.path.exists(f'{ou}/{nom}-d.npy') else None; NEZ=set() if 'arete' not in R else NEZ_; X=matieres_tenues(); matieres_orques(X); A,C=source(nom,X); P=A['P']; I=A['I']; s=R['ech']; N=A['N']; tete=A['W'][:,N.index('head')]; cou=A['W'][:,N.index('neck_01')]; Q0=C['P']; e=Q0[I['helper-l-eye']].mean(0); e0=P[I['helper-l-eye']].mean(0); body=I['body']; P=P+(np.array([0,e[1],e[2]])-np.array([0,e0[1],e0[2]]))*np.clip(tete+cou*.5,0,1)[:,None]
    xz=lambda u,v:((u-R['milieu'])*s,e[2]-(v-R['oeil'][0])*s); y_=lambda u:e[1]+(u-R['oeil'][1])*s; zf=lambda v:(lambda q:np.interp(v,q[:,0],q[:,1]))(np.array([np.array(R['zz'][0])-400,*R['zz'],np.array(R['zz'][-1])+400],float)); K=np.load(D+'corres.npy'); fin=np.load(D+'corres-fin.npz'); lieu=(lambda j:P[K[j]]) if PR3 is None else (lambda j:(P[fin['f'][j]]*fin['p'][j][:,None]).sum(0)); q=np.load(f'{ou}/{nom}-f.npy')
    # x et z, de face : les points de FaceMesh, rendus symétriques à moitié (un visage peint ne l'est jamais tout à fait)
    F=[f for g_,f in A['F'] if g_=='body']; bv=BVHTree.FromPolygons([V(p) for p in P],F); src=[];but=[]; vus=set(); caches=[]
    def cache(v): h=bv.ray_cast(V((P[v,0],-1,P[v,2])),V((0,1,0))); return h[0] is not None and P[v,1]-h[0][1]>.007   # un sommet caché derrière la peau (dedans de la bouche, de l'orbite) ne vaut rien comme repère
    for j,v in enumerate(K):
        if v<0 or v in vus and PR3 is None: continue
        if j in NEZ: caches.append(j); continue
        if 'nez' in R and PR3 is None and abs(q[j,0]-R['milieu'])>.55*R['nez'][0] and abs(q[j,0]-R['milieu'])<R['nez'][0]*1.45 and R['nez'][1]-34<q[j,1]<R['nez'][1]+40: continue
        if j in PAUP and 'paupiere' in R or j in(61,291,76,306,62,292,78,308,57,287,185,409,146,375,95,324,191,415,184,408,183,407,96,325,77,307,40,270) and 'bouche' in R and abs(q[j,0]-R['milieu'])>R['bouche'][0]*.80 or cache(v): caches.append(j); continue
        vus.add(v if PR3 is None else -j-9); src.append(lieu(j)); but.append(xz(*q[j,:2]))
    # posés à la main (de face, puis profondeur sur le profil) : le coin de la bouche, l'aile du nez et son pli, le bord des paupières
    dep=lambda n:(lambda t_:(cible(t_,n,1),t_)[1])(np.zeros((len(P),3))); my=[]
    def main_(v,u,h,p):
        for m in(1,-1): w_=P[v]*[m,1,1]; src.append(w_); but.append((m*u*s,xz(0,h)[1])); my.append((w_,y_(p)))
    if 'nez' in R:
        l_,h_,p_,cr_=R['nez']; t_=dep('nose/nose-flaring-incr')[:,0]; main_(int(np.argmax(np.where(P[:,0]>0,t_,0))),l_-4,h_,p_); t_=np.abs(dep('nose/nose-scale-horiz-incr')[:,0]); nz_=[v for v in body if t_[v]>.8*t_.max() and P[v,0]>0]; PR3 is None and main_(nz_[np.argmax(P[nz_,0])],l_+5,h_+4,cr_)
    if 'arete' in R:   # le grand nez crochu : son arête et ses côtés
        for j,(h_,p_) in R['arete'].items(): v=K[j]; src.append(P[v]); but.append((0,xz(0,h_)[1])); my.append((P[v],y_(p_)))
        for j,(u_,h_,p_) in R['cotes_nez'].items():
            if K[j]>=0: main_(K[j],u_,h_,p_)
        for j,h_ in((164,395),(0,414)): v=K[j]; src.append(P[v]); but.append((0,xz(0,h_)[1])); my.append((P[v],y_({395:1570,414:1572}[h_])))
        for j,u_,h_,p_ in((267,24,412,1580),(391,40,372,1604),(423,56,372,1626),(426,72,396,1650)):
            if K[j]>=0: main_(K[j],u_,h_,p_)
    if 'bouche' in R:
        t_=np.abs(dep('mouth/mouth-scale-horiz-incr')[:,0]); t_[[v for v in range(len(P)) if v not in set(body)]]=0; cx_=np.array([v for v in body if t_[v]>.9*t_.max() and P[v,0]>0]); c_=P[cx_].mean(0); b_=np.array([v for v in body if P[v,0]>0 and t_[v]>.3*t_.max() and not cache(v)]); v=b_[np.argmin(np.abs(P[b_,0]-c_[0])+np.abs(P[b_,2]-c_[2]))]; print('coin de la bouche',((P[v]-e)*1000).round(),'->',np.round(np.array(R['bouche'][:2])*s*1000)); main_(v,*R['bouche'])
    if 'paupiere' in R:   # le bord de l'ouverture : on le cherche autour du globe, on le pose sur le contour peint
        G=P[I['helper-l-eye']]; E_=G.mean(0); re=(G.max(0)-G.min(0))[2]/2; haut_,bas_=np.array(R['paupiere'][0]),np.array(R['paupiere'][1]); bord=[]
        for t in np.linspace(0,2*pi,32,endpoint=False):
            for k in np.linspace(.15,1.9,60):
                c_=E_+np.array([cos(t)*k*re,0,math.sin(t)*k*re]); h=bv.ray_cast(V((c_[0],-1,c_[2])),V((0,1,0)))
                if h[0] is not None and (h[0][1]<E_[1]-math.sqrt(max(0,1-k*k))*re-.0002):
                    f_=F[h[2]]; bord.append(f_[int(np.argmin([np.linalg.norm(P[v]-np.array(h[0])) for v in f_]))]); break
        bord=np.unique(bord); x0,x1=P[bord,0].min(),P[bord,0].max(); vi,ve=bord[np.argmin(P[bord,0])],bord[np.argmax(P[bord,0])]; r_=R['rayon']; cz=R['oeil'][0]; print('paupière',len(bord),'sommets, ouverture (mm)',((x1-x0)*1000).round(1),((P[bord,2].max()-P[bord,2].min())*1000).round(1))
        for v in bord:
            t=(P[v,0]-x0)/(x1-x0); lig=P[vi,2]*(1-t)+P[ve,2]*t; arc=haut_ if P[v,2]>lig else bas_; u=arc[0,0]*(1-t)+arc[-1,0]*t; h_=np.interp(u,arc[:,0],arc[:,1]); ro=math.hypot(u-R['iris'],h_-cz); main_(v,u,h_,R['cornee']+r_-math.sqrt(max(0,(r_+2.5)**2-ro**2)))
    src,but=np.array(src),np.array(but); mil=np.abs(src[:,0])<.004; but[mil,0]*=.2
    g=np.concatenate([src,src*[-1,1,1]]); b=np.concatenate([but,but*[-1,1]]); 
    # les oreilles et le crâne
    F=[f for g_,f in A['F'] if g_=='body']; T_=np.array([v for v in body if tete[v]>.9]); L_=T_[P[T_,0]>.035]
    if nom=='orque': o=L_[P[L_,0]>P[L_,0].max()-.030]; np.save(D+'oreille.npy',o)   # chez l'orque l'oreille se détache bien : ses sommets servent à toutes les têtes
    else: o=np.load(D+'oreille.npy')
    cy=P[o,1]; zo=P[o,2]; O_={}
    bv=BVHTree.FromPolygons([V(p) for p in P],F); tip=o[np.argmax(zo)]; lob=o[np.argmin(zo)]; O_['pointe']=tip; O_['lobe']=lob; pt,pl=P[tip],P[lob]; dos=lambda t:(lambda z:o[np.argmax(np.where(np.abs(P[o,2]-z)<.006,P[o,1],-9.))])(pt[2]*(1-t)+pl[2]*t); av=lambda t:(lambda z:o[np.argmin(np.where(np.abs(P[o,2]-z)<.006,P[o,1],9.))])(pt[2]*(1-t)+pl[2]*t); O_['dos1']=dos(.30); O_['dos2']=dos(.62); O_['bord']=av(.16); O_['haut']=av(.34); O_['tragus']=av(.62)
    es,eb,ey=[],[],[]
    for n,f,p in R['oreille']: v=O_[n]; es.append(P[v]); eb.append(xz(*f)); ey.append(y_(p[0])); print(n,(P[v]-e).round(3),'->',(round(eb[-1][0],3),round(ey[-1]-e[1],3),round(eb[-1][1]-e[2],3)))
    M_=T_[(np.abs(P[T_,0])<.004)&(P[T_,2]>e[2]+.045)|(np.abs(P[T_,0])<.004)&(P[T_,1]>e[1]+.10)&(P[T_,2]>e[2]-.085)]; c0=np.array([e[1]+(R['centre'][0]-R['oeil'][1])*s*.98,e[2]+.0]); cr=np.array([(x,zf(z)) for x,z in R['crane']]); cw=np.stack([y_(cr[:,0]),xz(0,cr[:,1])[1]],1)-c0; ang=np.unwrap(np.arctan2(cw[:,1],-cw[:,0])); ray=np.linalg.norm(cw,axis=1)
    cs,cb=[],[]
    for v in M_:
        d=P[v,1:]-c0; a=np.arctan2(d[1],-d[0]); a=a if a>-1.2 else a+2*pi
        if ang.min()<=a<=ang.max(): r=np.interp(a,ang,ray); cs.append(P[v]); cb.append(c0+np.array([-cos(a),math.sin(a)])*r)
    cs,cb=np.array(cs),np.array(cb); ls,lb=[],[]
    for z,l in R['larg']:
        zw=xz(0,z)[1]; zs=e[2]+(zw-e[2])*(P[T_,2].max()-e[2])/max(cb[:,1].max()-e[2],1e-6); r=T_[(np.abs(P[T_,2]-zs)<.008)&(P[T_,0]>0)]; print('crâne',z,len(r)); v=r[np.argmax(P[r,0])]; ls.append(P[v]); lb.append((l*s,zw))
    ks,kb,ky=[],[],[]   # le cou : par hauteur, sa demi-largeur de face, son devant et sa nuque de profil
    B_=np.array([v for v in body if e[2]-.26*kt<P[v,2]<e[2]-.04*kt and abs(P[v,0])<.13])
    for z,l,ce,nu in R.get('cou',()):   # hauteur (px de face), demi-largeur, profondeur du point le plus large, nuque
        zw=xz(0,z)[1]; r=B_[np.abs(P[B_,2]-zw)<.007]
        if nu: mi=r[np.abs(P[r,0])<.012]; v=mi[np.argmax(P[mi,1])]; ks.append(P[v]*[0,1,1]); kb.append((0,zw)); ky.append(y_(nu))
        r2=r[(P[r,1]>e[1]+.085)&(P[r,0]>0)&(P[r,0]<.10)&(cou[r]>.35)]
        if l and len(r2): 
            v=r2[np.argmax(P[r2,0])]; print('cou',z,(P[v]-e).round(3),'->',round(l*s,3),round(y_(ce)-e[1],3))
            for sg in(1,-1): ks.append(P[v]*[sg,1,1]); kb.append((sg*l*s,zw)); ky.append(y_(ce))
    for z,av_ in R.get('gorge',()):   # le devant du cou, sous le menton
        zw=xz(0,z)[1]; r=B_[(np.abs(P[B_,2]-zw)<.007)&(np.abs(P[B_,0])<.012)]; v=r[np.argmin(P[r,1])]; print('gorge',z,(P[v]-e).round(3),'->',round(y_(av_)-e[1],3)); ks.append(P[v]*[0,1,1]); kb.append((0,zw)); ky.append(y_(av_))
    if 'dessous' in R:   # un double menton : le dessous, du menton à la gorge, suit le contour de l'image à longueur égale ; plus bas, le cou reste où il est
        c1=np.array([e[1]+.070*kt,e[2]-.108*kt]); so=[]
        for th in np.radians(np.linspace(-12,-72,25)):
            u=np.array([-cos(th),math.sin(th)]); h=bv.ray_cast(V((0,*(c1+u*.3))),V((0,*-u)))[0]; so.append(np.array(h)[1:])
        so=np.array(so); i0=int(np.argmin(np.abs(so[:,0]-(e[1]-.018*kt)))); so=so[i0:]; to=np.array([(y_(x),xz(0,z)[1]) for z,x in R['dessous']]); ab=lambda C:np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; asl,ato=ab(so),ab(to); print('dessous',(so[0]-e[1:]).round(3),(so[-1]-e[1:]).round(3),'->',(to[0]-e[1:]).round(3),(to[-1]-e[1:]).round(3))
        for t in np.linspace(0,1,7): p_=[float(np.interp(t*asl[-1],asl,so[:,k])) for k in(0,1)]; b_=[float(np.interp(t*ato[-1],ato,to[:,k])) for k in(0,1)]; ks.append(np.array([0,*p_])); kb.append((0,b_[1])); ky.append(b_[0])
        for dz in(.215,.245):
            r=B_[(np.abs(P[B_,2]-e[2]+dz*kt)<.009)&(np.abs(P[B_,0])<.012)]
            if len(r): v=r[np.argmin(P[r,1])]; ks.append(P[v]*[0,1,1]); kb.append((0,P[v,2])); ky.append(P[v,1])
    ls,lb,es,eb=map(np.array,(ls,lb,es,eb)); ks,kb,ky=np.array(ks).reshape(-1,3),np.array(kb).reshape(-1,2),np.array(ky); sy=lambda a:a*[-1,1,1]; sb=lambda a:a*[-1,1]
    Sx=np.concatenate([g,es,sy(es),cs,ls,sy(ls),ks]); Bx=np.concatenate([b,eb,sb(eb),np.stack([0*cb[:,0],cb[:,1]],1),lb,sb(lb),kb]); Sx,u=np.unique(Sx.round(6),axis=0,return_index=True); Bx=Bx[u]; fx=RBFInterpolator(Sx,Bx-Sx[:,[0,2]],kernel='thin_plate_spline',smoothing=2e-6,neighbors=None)
    # y, de profil : le contour du milieu, les points du côté, les oreilles, le crâne
    pr=np.array([(x,zf(z)) for x,z in R['profil']]); ms=[];mb=[]
    for j in(10,151,9,8,168,6,197,195,5,4,1,19,94,2,164,0,11,12,13,14,15,16,17,18,200,199,175):
        if j in NEZ: continue
        v=K[j]; ms.append(lieu(j)); mb.append(y_(np.interp(q[j,1],pr[:,1],pr[:,0])))
    for j,x in (R['cote'] if PR3 is None else {j:PR3[j] for j in range(len(q)) if q[j,0]>R['milieu']+8}).items():
        v=K[j]
        if v<0 or j in caches or j in BORD or j>=468 and PR3 is not None: continue
        k=.0275/.0275; y=y_(x); ms+=[lieu(j),lieu(j)*[-1,1,1]]; mb+=[y,y]
    print('écartés',caches); ms+=[a for a,_ in my]; mb+=[b_ for _,b_ in my]
    Sy=np.concatenate([np.array(ms),es,sy(es),cs,ks]); By=np.concatenate([np.array(mb),ey,ey,cb[:,0],ky]); Sy,u=np.unique(Sy.round(6),axis=0,return_index=True); By=By[u]; fy=RBFInterpolator(Sy,(By-Sy[:,1])[:,None],kernel='thin_plate_spline',smoothing=1e-5)
    pres=1-st(np.abs(P[:,0]),.105,.150)*(1-st(tete,.5,.9)*(nom=='gobelin')); w=pres*st(P[:,2],e[2]-.255*kt,e[2]-.165*kt)*(st(tete+cou,.05,.4) if not bete else 1); ba_=R.get('bas',(.205,.135) if bete else (.235,.150)); wi=pres*st(P[:,2],e[2]-ba_[0]*kt,e[2]-ba_[1]*kt); H=np.nonzero(w>0)[0]; N_=P.copy(); d=np.zeros_like(P); d[H][:,:]=0; dx=fx(P[H]); d[H,0]=dx[:,0]; d[H,2]=dx[:,1]; d[H,1]=fy(P[H])[:,0]
    if PR3 is not None:   # le dedans de la bouche et du nez suit la peau qui le couvre : sans quoi il la traverse
        c_=[v for v in body if abs(P[v,0])<.044*kt and e[2]-.108*kt<P[v,2]<e[2]-.022*kt and P[v,1]<e[1]+.10*kt]; bp=[(v,bv.ray_cast(V((P[v,0],-1,P[v,2])),V((0,1,0)))[0]) for v in c_]; bp=[(v,np.array(h)) for v,h in bp if h is not None and P[v,1]-h[1]>.0025]; ve=[v for v,_ in bp]; ho=np.array([h for _,h in bp]); a_=fx(ho); d[ve,0]=a_[:,0]; d[ve,2]=a_[:,1]; d[ve,1]=fy(ho)[:,0]+.0015; print('dedans',len(ve))
    if PR3 is not None:   # tant de repères se contredisent un peu : on lisse le déplacement (jamais la peau elle-même), pour qu'il ne plisse pas la joue
        ar=np.array(sorted({tuple(sorted((f_[a],f_[(a+1)%len(f_)]))) for f_ in F for a in range(len(f_))})); dg=np.maximum(np.bincount(ar.ravel(),minlength=len(P)),1); lis=(w>0)*(np.bincount(ar.ravel(),minlength=len(P))>0)*R.get('lisse',.6); u_=(P[:,0]+d[:,0])/s; h_=R['oeil'][0]-(P[:,2]+d[:,2]-e[2])/s; u_=np.abs(u_); lis*=1-np.maximum.reduce([(1-st(u_,l_+4,l_+24))*st(h_,a_-20,a_)*(1-st(h_,b_,b_+16)) for l_,a_,b_ in((R['nez'][0]+6,R['oeil'][0],R['nez'][1]+26),(R['bouche'][0]+8,R['nez'][1],R['bouche'][1]+34),(R['paupiere'][0][-1][0]+10,R['oeil'][0]-26,R['oeil'][0]+22))])*(P[:,1]<e[1]+.03); lis[o]*=.3; lis[[int(np.argmin(np.linalg.norm(P-P[v]*[-1,1,1],axis=1))) for v in o]]*=.3
        for _ in range(R.get('tours',6)): mo=np.zeros_like(d); np.add.at(mo,ar[:,0],d[ar[:,1]]); np.add.at(mo,ar[:,1],d[ar[:,0]]); d+=lis[:,None]*(mo/dg[:,None]-d)
    Nv=P+d
    # l'oreille : une feuille. On garde le creux et l'épaisseur du modèle de part et d'autre de son plan, et l'on pose ce plan sur celui de l'image
    ro=np.array([(y_(p_[0]),xz(0,zf(p_[1]))[1],1,(f_[0]-R['milieu'])*s) for _,f_,p_ in R['oreille']]); pl_=np.linalg.lstsq(ro[:,:3],ro[:,3],rcond=None)[0]; miroir=np.array([int(np.argmin(np.linalg.norm(P-P[v]*[-1,1,1],axis=1))) for v in o])
    for co_,m in((o,1),(miroir,-1)): B1=np.c_[P[co_][:,1:],np.ones(len(co_))]; ps=np.linalg.lstsq(B1,P[co_,0]*m,rcond=None)[0]; dl_=P[co_,0]*m-B1@ps; k_=st(P[co_,0]*m,.052*kt,.066*kt) if bete else st(P[co_,0]*m,.046,.056); av_=y_(dict((n_,p_[0]) for n_,_,p_ in R['oreille'])['haut']); k_=k_*st(Nv[co_,1],av_+.001,av_+.013); vx=np.c_[Nv[co_][:,1:],np.ones(len(co_))]@pl_+dl_*.85; Nv[co_,0]=m*(Nv[co_,0]*m*(1-k_)+vx*k_)
    # derrière la mâchoire et sous l'oreille, on lisse : le cou s'élargit sans pli
    m_=st(cou,.10,.40)*st(P[:,1],e[1]+.045,e[1]+.075)*st(P[:,2],e[2]-.25*kt,e[2]-.20*kt)*(1-st(P[:,2],e[2]-.085*kt,e[2]-.060*kt)); m_[o]=0; ar=np.array(sorted({tuple(sorted((f_[a],f_[(a+1)%len(f_)]))) for f_ in F for a in range(len(f_))})); dg=np.bincount(ar.ravel(),minlength=len(P)); m_[dg==0]=0; dg[dg==0]=1   # (un point sans voisin — ceux qui taillent les habits — ne bouge pas)
    for _ in range(14): mo=np.zeros_like(Nv); np.add.at(mo,ar[:,0],Nv[ar[:,1]]); np.add.at(mo,ar[:,1],Nv[ar[:,0]]); Nv+=.6*m_[:,None]*(mo/dg[:,None]-Nv)
    if nom=='orque':   # l'encolure de taureau : plus bas que l'oreille, la nuque est aussi large que la mâchoire
        zs_=np.array([xz(0,z)[1] for z in(720,650,600,550,505,465)]); oo=np.zeros(len(P),bool); oo[o]=oo[miroir]=True; kk=np.interp(Nv[:,2],zs_,[1,1.18,1.26,1.20,1.11,1.])
        ma=(1-st(np.abs(Nv[:,0]),.085,.135))*np.maximum(st(P[:,1],e[1]+.040,e[1]+.085),st(-Nv[:,2],-zs_[3],-zs_[2]))*st(cou+tete,.05,.5); ma[oo]=0; Nv[:,0]*=1+(kk-1)*ma
    delta=(Nv-Q0)*w[:,None]; F_=Q0+delta
    # la place de chaque sommet dans les deux images
    uf=np.stack([R['milieu']+F_[:,0]/s,R['oeil'][0]-(F_[:,2]-e[2])/s],1); zi=lambda v:(lambda q:np.interp(v,q[:,1],q[:,0]))(np.array([np.array(R['zz'][0])-400,*R['zz'],np.array(R['zz'][-1])+400],float)); up=np.stack([R['oeil'][1]+(F_[:,1]-e[1])/s,zi(uf[:,1])],1)
    if nom=='gobelin':   # de profil, la grande oreille cache un morceau du crâne et du cou : ils prennent la peau d'à côté
        cache_=_dedans(up,((1858,190),(1872,160),(1900,142),(1950,112),(2000,95),(2050,80),(2110,56),(2160,38),(2160,60),(2105,110),(2072,150),(2050,200),(2026,258),(1990,322),(1952,348),(1912,364),(1880,388),(1846,376),(1843,330),(1856,270),(1850,215))); cache_[o]=cache_[miroir]=False; cache_&=np.abs(uf[:,0]-R['milieu'])<np.interp(up[:,0],[1880,1900,1950,2000,2060],[0,176,182,176,160]); zt=np.interp(up[:,0],[1850,1872,1900,1950,2000,2050,2110,2160],[200,160,142,112,95,80,56,38]); up[cache_,1]=np.maximum(24,zt-8-(up[:,1]-zt)*.35)[cache_]; print('sous l oreille',cache_.sum())
        lv=(np.abs(uf[:,0]-R['milieu'])<np.interp(uf[:,1],[376,400,430],[30,18,8]))&(uf[:,1]>374)&(uf[:,1]<434)&(up[:,0]>1552); sg_=np.sign(uf[:,0]-R['milieu'])+(uf[:,0]==R['milieu']); hw=np.interp(uf[:,1],[376,400,430],[34,22,12]); uf[lv,0]=(R['milieu']+sg_*(2*hw-np.abs(uf[:,0]-R['milieu'])))[lv]   # et la lèvre du haut, cachée de face par le nez
    print('écart de face (px)',np.abs(fx(Sx)+Sx[:,[0,2]]-Bx).mean()/s,'profil',np.abs(fy(Sy)[:,0]+Sy[:,1]-By).mean()/s,'déplacé (mm)',np.linalg.norm(delta[H],axis=1).mean()*1000); np.savez_compressed(D+nom+'.npz',delta=delta.astype('f4'),face=uf.astype('f4'),profil=up.astype('f4'),w=wi.astype('f4'),tete=KT[nom])
if __name__=='__main__':
    if sys.argv[1]=='corres': corres(*sys.argv[2:5])
    else: forme(sys.argv[1],sys.argv[2])
