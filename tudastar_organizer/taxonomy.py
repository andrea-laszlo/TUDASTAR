from dataclasses import dataclass


@dataclass(frozen=True)
class Subcategory:
    name: str
    scope: str


@dataclass(frozen=True)
class Category:
    name: str
    scope: str
    children: tuple = ()


_BASE_CATEGORIES = (
    Category(
        "00_INDEX_ES_IRANYITAS",
        "Szervezeti alapdokumentumok, áttekintések, beszámolók és tervek.",
        (
            Subcategory("Áttekintés", "Szervezeti alapdokumentumok, SZMSZ, stratégiák, küldetés."),
            Subcategory("Beszámolók", "Éves beszámolók, vezetői és testületi jelentések."),
            Subcategory("Tervezés", "Munkatervek, éves tervek, ütemezések, prioritások."),
            Subcategory("Irányítás", "Döntések, határozatok, irányítási folyamatok."),
        ),
    ),
    Category(
        "01_PALYAZATOK_ES_PROJEKTEK",
        "Pályázatok, projektek és nemzetközi együttműködések anyagai.",
        (
            Subcategory("Pályázatok", "Pályázati kiírások, benyújtott anyagok, szerződések."),
            Subcategory("Projektek", "Projekttervek, beszámolók, zárójelentések."),
            Subcategory(
                "Nemzetközi projektek",
                "Nemzetközi és EU-s pályázatok, konzorciumi anyagok.",
            ),
            Subcategory("Horizon Europe", "Horizon Europe pályázatok és projektek."),
        ),
    ),
    Category(
        "02_PENZUGY_ES_ELSZAMOLAS",
        "Költségvetés, elszámolás, számlák és pénzügyi jelentések.",
        (
            Subcategory("Költségvetés", "Költségvetések, tervezési táblák, előirányzatok."),
            Subcategory("Elszámolás", "Elszámolások, bizonylatok, teljesítésigazolások."),
            Subcategory("Számlák", "Számlák, díjbekérők, utalási bizonylatok."),
            Subcategory(
                "Pénzügyi jelentések",
                "Pénzügyi kimutatások, riportok, audit anyagok.",
            ),
        ),
    ),
    Category(
        "03_HR_ES_SZEMELYI",
        "Személyi anyagok, munkaügy, álláshirdetések és szervezeti adatok.",
        (
            Subcategory(
                "Személyi iratok",
                "Munkaszerződések, személyi anyagok, nyilatkozatok.",
            ),
            Subcategory("Munkaügy", "Munkaügyi dokumentumok, jelenlét, szabadság."),
            Subcategory(
                "Álláshirdetések",
                "Álláshirdetések, pályázók anyagai, kiválasztás.",
            ),
            Subcategory("Szervezeti adatok", "Szervezeti ábra, munkakörök, beosztások."),
        ),
    ),
    Category(
        "04_BESZERZES_ES_SZERZODESEK",
        "Szerződések, beszerzések, ajánlatkérések és szállítók.",
        (
            Subcategory("Szerződések", "Szerződések, megállapodások, mellékleteik."),
            Subcategory("Beszerzések", "Beszerzési eljárások, ajánlatok, döntések."),
            Subcategory("Ajánlatkérések", "Ajánlatkérések, beérkezett ajánlatok."),
            Subcategory("Szállítók", "Szállítói adatok, minősítések, kapcsolattartás."),
        ),
    ),
    Category(
        "05_UTAZAS_ES_MOBILITAS",
        "Utazási kérelmek, elszámolások, kiküldetések és mobilitás.",
        (
            Subcategory("Utazási kérelmek", "Utazási és kiküldetési kérelmek."),
            Subcategory("Elszámolások", "Utazási elszámolások, jegyek, számlák."),
            Subcategory("Kiküldetések", "Kiküldetési rendelkezések, programok."),
            Subcategory(
                "Mobilitás",
                "Mobilitási programok, Erasmus, vendégoktatás.",
            ),
        ),
    ),
    Category(
        "06_JOG_SZABALYZATOK_ES_MEGFELELES",
        "Szabályzatok, megfelelés, adatvédelem és jogi állásfoglalások.",
        (
            Subcategory("Szabályzatok", "Belső szabályzatok, eljárásrendek."),
            Subcategory("Megfelelés", "Megfelelési anyagok, ellenőrzések, kockázatok."),
            Subcategory("Adatvédelem", "Adatvédelmi tájékoztatók, GDPR anyagok."),
            Subcategory(
                "Jogi állásfoglalások",
                "Jogi vélemények, szerződéses jogi kérdések.",
            ),
        ),
    ),
    Category(
        "07_ADMINISZTRACIO_ES_IRATKEZELES",
        "Iktatás, levelezés, nyomtatványok és iratkezelési szabályok.",
        (
            Subcategory(
                "Iktatás",
                "Iktatási segédletek, nyilvántartások, iktatókönyvek.",
            ),
            Subcategory("Levelezés", "Általános levelezés, feljegyzések."),
            Subcategory(
                "Nyomtatványok",
                "Kitöltendő nyomtatványok, formanyomtatványok.",
            ),
            Subcategory(
                "Iratkezelési szabályok",
                "Iratkezelési szabályzatok, selejtezési jegyzőkönyvek.",
            ),
        ),
    ),
    Category(
        "08_HIVATALOS_IRATOK_ES_IKTATAS",
        "Hivatalos levelek, határozatok, igazolások és beadványok.",
        (
            Subcategory(
                "Hivatalos levelek",
                "Hivatalos levelek, megkeresések, válaszok.",
            ),
            Subcategory("Határozatok", "Határozatok, döntések, végzések."),
            Subcategory("Igazolások", "Igazolások, tanúsítványok, nyilatkozatok."),
            Subcategory("Beadványok", "Beadványok, kérelmek, hivatalos űrlapok."),
        ),
    ),
    Category(
        "08_INTEZMENYI_ADATOK_ES_ARCULAT",
        "Intézményi adatok, arculati anyagok, logók és sablonok.",
        (
            Subcategory(
                "Arculati anyagok",
                "Arculati kézikönyvek, design anyagok, sablonok.",
            ),
            Subcategory("Logók", "Logók, emblémák, változatok."),
            Subcategory(
                "Intézményi adatok",
                "Intézményi alapadatok, elérhetőségek, bemutatkozás.",
            ),
            Subcategory(
                "Sablonok",
                "Levél-, prezentáció- és dokumentumsablonok.",
            ),
        ),
    ),
    Category(
        "09_KUTATAS_ES_OPEN_SCIENCE",
        "Kutatások, publikációk, open science és nemzetközi kutatások.",
        (
            Subcategory("Kutatások", "Kutatási tervek, jelentések, adatgyűjtések."),
            Subcategory("Publikációk", "Tanulmányok, cikkek, könyvfejezetek."),
            Subcategory(
                "Open science",
                "Open science, adatkezelési tervek, repozitóriumok.",
            ),
            Subcategory(
                "Nemzetközi kutatások",
                "Nemzetközi kutatási együttműködések.",
            ),
        ),
    ),
    Category(
        "10_KOMMUNIKACIO_ES_RENDEZVENYEK",
        "Sajtó, rendezvények, belső kommunikáció és hírlevelek.",
        (
            Subcategory("Sajtó", "Sajtómegjelenések, közlemények, interjúk."),
            Subcategory("Rendezvények", "Rendezvényszervezés, meghívók, programok."),
            Subcategory(
                "Belső kommunikáció",
                "Belső tájékoztatások, hirdetmények.",
            ),
            Subcategory("Hírlevelek", "Hírlevelek, hírek, összefoglalók."),
        ),
    ),
    Category(
        "11_RENDSZEREK_ES_DIGITALIS_ESZKOZOK",
        "Rendszerek, informatika, eszközök és licencek.",
        (
            Subcategory(
                "Rendszerek",
                "Rendszerleírások, üzemeltetési dokumentumok.",
            ),
            Subcategory(
                "Informatika",
                "Informatikai szabályzatok, hálózat, biztonság.",
            ),
            Subcategory(
                "Eszközök",
                "Eszköznyilvántartás, leltárak, használati útmutatók.",
            ),
            Subcategory(
                "Licencek",
                "Szoftverlicencek, előfizetések, szerződések.",
            ),
        ),
    ),
    Category(
        "12_KEPZESEK_ES_TUDASANYAGOK",
        "Képzések, tananyagok, tudásbázis és előadások.",
        (
            Subcategory(
                "Képzések",
                "Képzési programok, jelentkezések, tanúsítványok.",
            ),
            Subcategory("Tananyagok", "Tananyagok, jegyzetek, feladatlapok."),
            Subcategory("Tudásbázis", "Belső tudásbázis, útmutatók, GYIK."),
            Subcategory(
                "Előadások",
                "Előadásanyagok, prezentációk, kutatási szemináriumok.",
            ),
        ),
    ),
    Category(
        "13_MEDIA",
        "Képek, videók, hangok és grafikai források témakör szerint.",
        (
            Subcategory(
                "Rendezvények",
                "Rendezvényfotók, videók, hanganyagok.",
            ),
            Subcategory("Arculat", "Arculati médiák, logók, grafikai források."),
            Subcategory("Intézmény", "Intézményi fotók, épület, portrék."),
            Subcategory("Kutatás", "Kutatási ábrák, adatvízualizációk, médiák."),
            Subcategory("Oktatás", "Oktatási médiák, előadásfelvételek."),
            Subcategory("Egyéb", "Médiák, amelyek más témába nem sorolhatók."),
        ),
    ),
    Category(
        "99_BESOROLATLAN",
        "Besorolhatatlan fájlok indoklással és legjobb javaslattal.",
        (),
    ),
)


def _with_general(category):
    if not category.children or category.name == '13_MEDIA':
        return category
    general = Subcategory('Általános', 'A kategória általános dokumentumai.')
    return Category(category.name, category.scope, (general,) + category.children)

CATEGORIES = tuple(_with_general(category) for category in _BASE_CATEGORIES)
