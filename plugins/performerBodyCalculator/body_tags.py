import operator
import re
from enum import Enum
from dataclasses import dataclass, field

@dataclass
class StashTagDC:
    name: str = None
    threshold: tuple = None
    description: str = ""
    aliases: list[str] = field(default_factory=list)
    image: str = None

    def tag_create_input(self, tag_name, alias_id):
        create_input = {"name": self.name or tag_name}
        create_input["description"] =  "[Managed By: PBC Plugin]\n"+self.description
        self.aliases.append(alias_id)
        create_input["aliases"] = self.aliases
        if self.image:
            create_input["image"] = self.image
        return create_input

class StashTagEnum(Enum):
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}.{self.name}"
    def __str__(self) -> str:
        return f"{self.__class__.__name__}.{self.name}"

class StashTagEnumComparable(StashTagEnum):
    def __new__(cls, *args):
        obj = object.__new__(cls)
        obj._order_ = len(cls.__members__)
        return obj

    def __gt__(self, other):
        try:
            return self._order_ > other._order_
        except:
            pass
        return NotImplemented

    def __lt__(self, other):
        try:
            return self._order_ < other._order_
        except:
            pass
        return NotImplemented
    
    def within_threshold(self, compare_value):
        if not self.value.threshold:
            return
        op, value = self.value.threshold
        if op == operator.contains:
            return op(value, compare_value)
        return op(compare_value, value)

    @classmethod
    def match_threshold(cls, compare_value):
        for enum in cls:
            if enum.within_threshold(compare_value):
                return enum
            
class PBCError(StashTagEnum):
    BAD_MEASUREMENTS = StashTagDC(description="performer measurements could not be parsed by PBC")
    NO_BODYSHAPE_MATCH = StashTagDC(description="Could not determine bodyshape from given measurements")

# body mass index determined from calculate_bmi()
class BodyMassIndex(StashTagEnum):
    SEVERELY_UNDERWEIGHT = StashTagDC(description='BMI: Severely Underweight')
    UNDERWEIGHT = StashTagDC(description='BMI: Underweight')
    HEALTHY = StashTagDC(description='BMI: Healthy')
    OVERWEIGHT = StashTagDC(description='BMI: Overweight')
    OBESE_CLASS_1 = StashTagDC(description='BMI: Obese Class 1')
    OBESE_CLASS_2 = StashTagDC(description='BMI: Obese Class 2')
    SEVERELY_OBESE = StashTagDC(description='BMI: Extremely Obese')

# Determined from Waist to Hip ratio
class HipSize(StashTagEnumComparable):
    WIDE = StashTagDC(threshold=(operator.le, 0.64))
    MEDIUM = StashTagDC(threshold=(operator.lt, 0.8))
    SLIM = StashTagDC(threshold=(operator.ge, 0.8))

class BreastCup(StashTagEnumComparable):
    AA = StashTagDC(threshold=(operator.contains, ['AA']))
    A  = StashTagDC(threshold=(operator.contains, ['A']))
    B  = StashTagDC(threshold=(operator.contains, ['B']))
    C  = StashTagDC(threshold=(operator.contains, ['C']))
    D  = StashTagDC(threshold=(operator.contains, ['D']))
    E  = StashTagDC(threshold=(operator.contains, ['E','DD']))
    F  = StashTagDC(threshold=(operator.contains, ['F','DDD','EE']))
    G  = StashTagDC(threshold=(operator.contains, ['G','DDDD']))
    H  = StashTagDC(threshold=(operator.contains, ['H','FF']))
    I  = StashTagDC(threshold=(operator.contains, ['I']))
    J  = StashTagDC(threshold=(operator.contains, ['J','GG']))
    K  = StashTagDC(threshold=(operator.contains, ['K']))
    L  = StashTagDC(threshold=(operator.contains, ['L','HH']))
    M  = StashTagDC(threshold=(operator.contains, ['M']))
    N  = StashTagDC(threshold=(operator.contains, ['N','JJ']))
    O  = StashTagDC(threshold=(operator.contains, ['O']))
    P  = StashTagDC(threshold=(operator.contains, ['P','KK']))
    Q  = StashTagDC(threshold=(operator.contains, ['Q']))
    R  = StashTagDC(threshold=(operator.contains, ['R','LL']))

# shape determined from calculate_shape()
class BodyShape(StashTagEnum):
    HOURGLASS = StashTagDC(
        "Figure: Hourglass",
        image="https://user-images.githubusercontent.com/14135675/225106804-d573bba1-7ca2-4c55-b1e1-d858c03040be.jpg",
        description='Hourglass:\nIf hips and bust are nearly equal in size with a well-defined waist that’s narrower than both.\n\nLegs and upper body are probably considered proportionate.\n\nShoulders may be slightly rounded, and most likely has a rounded buttocks.'
    )
    BOTTOM_HOURGLASS = StashTagDC(
        "Figure: Bottom Hourglass",
        image="https://user-images.githubusercontent.com/14135675/225106797-c818b1ab-d82d-4130-8184-b661c9fd7b44.jpg",
        description='Bottom hourglass:\nHas the general hourglass shape, but hip measurements are slightly larger than bust.'
    )
    TOP_HOURGLASS = StashTagDC(
        "Figure: Top Hourglass",
        image="https://user-images.githubusercontent.com/14135675/225106819-6462ac6a-8ca7-41ac-9cd5-467c9c80e7f1.jpg",
        description='Top hourglass:\nHas the general hourglass shape, but bust measurements are slightly larger than hips.'
    )
    SPOON = StashTagDC(
        "Figure: Spoon",
        image="https://user-images.githubusercontent.com/14135675/225106816-574eee46-d14c-4869-9137-6477bdedd2d5.jpg",
        description='Spoon:\nThe spoon body type is similar to the Triangle or “Pear” shape.\n\nHips are larger than bust or the rest of body and may have a “shelf”-like appearance.\n\nLikely has a defined waist. May also carry some weight in upper arms and upper thighs.'
    )
    TRIANGLE = StashTagDC(
        "Figure: Triangle",
        image="https://user-images.githubusercontent.com/14135675/225106820-6b8d71a7-3ba1-4aec-a763-a4e52e71363b.jpg",
        description='Triangle / “Pear”:\nShoulders and bust are narrower than hips.\n\nLikely to have slim arms and a fairly defined waist. waist most likely slopes out to hips.'
    )
    INVERTED_TRIANGLE = StashTagDC(
        "Figure: Inverted Triangle",
        image="https://user-images.githubusercontent.com/14135675/225106808-38ff54fa-a8cd-4f2e-b9b7-ae8ec6371357.jpg",
        description='Inverted triangle / “Apple”:\nShoulders and bust are larger than relatively narrow hips.'
    )
    RECTANGLE = StashTagDC(
        "Figure: Rectangle",
        image="https://user-images.githubusercontent.com/14135675/225106815-a4afdeda-835a-4888-b581-f382c18f3487.jpg",
        description='Rectangle / Straight / “Banana”:\nWaist measurements are about the same as hip or bust, and shoulders and hips are about the same width.'
    )
    DIAMOND = StashTagDC(
        "Figure: Diamond",
        image="https://user-images.githubusercontent.com/14135675/225106802-8cb88df8-7804-4f1f-a65c-c6e86a64698d.jpg",
        description='Diamond:\nBroader hips than shoulders, a narrow bust, and a fuller waistline.\n\nMay carry a little more weight in upper legs. May also have slender arms.'
    )
    OVAL = StashTagDC(
        "Figure: Oval",
        image="https://user-images.githubusercontent.com/14135675/225106814-e80f5cfe-c467-4b91-bd27-d9360dbb0894.jpg",
        description='Round / Oval:\nBust is larger than the rest of body, hips are narrow, and waist is fuller.'
    )

CURVY_SHAPES = [BodyShape.TOP_HOURGLASS, BodyShape.BOTTOM_HOURGLASS, BodyShape.HOURGLASS]
class BodyType(StashTagEnumComparable):
    # threshold based off of performer.bmi
    PETITE  = StashTagDC(threshold=None)
    CURVY   = StashTagDC(threshold=None)
    SKINNY  = StashTagDC(threshold=(operator.lt, 18))
    FIT     = StashTagDC(threshold=(operator.lt, 23))
    AVERAGE = StashTagDC(threshold=(operator.lt, 29))
    BBW     = StashTagDC(threshold=(operator.lt, 55))
    SSBBW   = StashTagDC(threshold=(operator.ge, 55))

# https://ourworldindata.org/human-height
# current implementation uses global average
# TODO - can further segment by country/continent factor, see:
# https://www.worlddata.info/average-bodyheight.php
# height means by ethnicity (US)
# https://thebonescience.com/blogs/journal/average-height-around-the-world
# height standard deviation (global)
# https://www.nber.org/system/files/working_papers/h0108/h0108.pdf
F_HEIGHT_MEAN = 164.7
F_HEIGHT_SD = 7.07
class HeightType(StashTagEnumComparable):
    # threshold based off of performer.height_cm
    TINY   = StashTagDC(threshold=(operator.le, F_HEIGHT_MEAN - F_HEIGHT_SD * 2))
    SHORT   = StashTagDC(threshold=(operator.lt, F_HEIGHT_MEAN - F_HEIGHT_SD))
    AVERAGE  = StashTagDC(threshold=(operator.lt, F_HEIGHT_MEAN + F_HEIGHT_SD))
    TALL    = StashTagDC(threshold=(operator.lt, F_HEIGHT_MEAN + F_HEIGHT_SD))
    VERY_TALL    = StashTagDC(threshold=(operator.ge, F_HEIGHT_MEAN + F_HEIGHT_SD * 2))

class BreastSize(StashTagEnumComparable):
    # threshold based off of performer.breast_volume
    TINY    = StashTagDC(threshold=(operator.lt, 16))
    SMALL   = StashTagDC(threshold=(operator.lt, 19))
    MEDIUM  = StashTagDC(threshold=(operator.lt, 23))
    LARGE   = StashTagDC(threshold=(operator.lt, 27))
    HUGE    = StashTagDC(threshold=(operator.lt, 31))
    MASSIVE = StashTagDC(threshold=(operator.ge, 31))

class ButtSize(StashTagEnumComparable):
    # threshold based off of performer.hips 
    TINY    = StashTagDC(threshold=(operator.lt, 28))
    SMALL   = StashTagDC(threshold=(operator.lt, 32))
    MEDIUM  = StashTagDC(threshold=(operator.lt, 40))
    LARGE   = StashTagDC(threshold=(operator.lt, 44))
    HUGE    = StashTagDC(threshold=(operator.lt, 48))
    MASSIVE = StashTagDC(threshold=(operator.ge, 48))

class HairColor(StashTagEnum):
    BLONDE      = StashTagDC(name="Hair: Blonde", description="Performer's hair color is blonde")
    PLATINUM    = StashTagDC(name="Hair: Platinum", description="Performer's hair color is platinum")
    STRAWBERRY  = StashTagDC(name="Hair: Strawberry", description="Performer's hair color is strawberry blonde")
    DIRTY_BLONDE = StashTagDC(name="Hair: Dirty Blonde", description="Performer's hair color is dirty blonde")
    LIGHT_BROWN = StashTagDC(name="Hair: Light Brown", description="Performer's hair color is light brown")
    BROWN       = StashTagDC(name="Hair: Brown", description="Performer's hair color is brown")
    DARK_BROWN  = StashTagDC(name="Hair: Dark Brown", description="Performer's hair color is dark brown")
    BLACK       = StashTagDC(name="Hair: Black", description="Performer's hair color is black")
    RED         = StashTagDC(name="Hair: Red", description="Performer's hair color is red")
    AUBURN      = StashTagDC(name="Hair: Auburn", description="Performer's hair color is auburn")
    GINGER      = StashTagDC(name="Hair: Ginger", description="Performer's hair color is ginger")
    GREY        = StashTagDC(name="Hair: Grey", description="Performer's hair color is grey")
    WHITE       = StashTagDC(name="Hair: White", description="Performer's hair color is white")
    PINK        = StashTagDC(name="Hair: Pink", description="Performer's hair color is pink")
    BLUE        = StashTagDC(name="Hair: Blue", description="Performer's hair color is blue")
    GREEN       = StashTagDC(name="Hair: Green", description="Performer's hair color is green")
    HAZEL       = StashTagDC(name="Hair: Hazel", description="Performer's hair color is hazel")
    AMBER       = StashTagDC(name="Hair: Amber", description="Performer's hair color is amber")
    PURPLE      = StashTagDC(name="Hair: Purple", description="Performer's hair color is purple")
    VARIOUS     = StashTagDC(name="Hair: Various", description="Performer has various/colored hair")

class EyeColor(StashTagEnum):
    BLUE        = StashTagDC(name="Eyes: Blue", description="Performer's eye color is blue")
    BROWN       = StashTagDC(name="Eyes: Brown", description="Performer's eye color is brown")
    GREEN       = StashTagDC(name="Eyes: Green", description="Performer's eye color is green")
    HAZEL       = StashTagDC(name="Eyes: Hazel", description="Performer's eye color is hazel")
    GREY        = StashTagDC(name="Eyes: Grey", description="Performer's eye color is grey")
    AMBER       = StashTagDC(name="Eyes: Amber", description="Performer's eye color is amber")
    BLACK       = StashTagDC(name="Eyes: Black", description="Performer's eye color is black")
    RED         = StashTagDC(name="Eyes: Red", description="Performer's eye color is red")
    PURPLE      = StashTagDC(name="Eyes: Purple", description="Performer's eye color is purple")
    VARIOUS     = StashTagDC(name="Eyes: Various", description="Performer has various/other eye color")

class Tattoos(StashTagEnum):
    YES = StashTagDC(name="Tattoos: Yes", description="Performer has tattoos")
    NO  = StashTagDC(name="Tattoos: No", description="Performer does not have tattoos")

class Piercings(StashTagEnum):
    YES = StashTagDC(name="Piercings: Yes", description="Performer has piercings")
    NO  = StashTagDC(name="Piercings: No", description="Performer does not have piercings")

# Hair color mapping adapted from PerformersToolkit (SW_WORDS / swatchKey)
HAIR_COLOR_MAP = [
    (re.compile(r'strawberry|rotblond|ross[oa] ?tiziano|venezian'), HairColor.STRAWBERRY),
    (re.compile(r'salt\s*(?:and|&|n)\s*pepper'), HairColor.GREY),
    (re.compile(r'dirty[\s-]*blond|dunkelblond|donkerblond|dark[\s-]*blond|ash[\s-]*brown'), HairColor.DIRTY_BLONDE),
    (re.compile(r'platinum|platin|platine|platino|hellblond|lichtblond|ice[\s-]*blond'), HairColor.PLATINUM),
    (re.compile(r'light[\s-]*brown|hellbraun|lichtbruin|ch[aâ]tain[\s-]*clair|casta[nñ]o[\s-]*claro|castanho[\s-]*claro|castano[\s-]*chiaro|caramel|golden[\s-]*brown'), HairColor.LIGHT_BROWN),
    (re.compile(r'dark[\s-]*brown|dunkelbraun|donkerbruin|ch[aâ]tain[\s-]*fonc|brun[\s-]*fonc|casta[nñ]o[\s-]*oscuro|castanho[\s-]*escuro|castano[\s-]*scuro|espresso'), HairColor.DARK_BROWN),
    (re.compile(r'auburn|mahogany|titian|kupfer|koper(?!.)|cobriz|ramato'), HairColor.AUBURN),
    (re.compile(r'ginger|copper|orange|rousse?\b|\broux\b|pelirroj|ruiv[oa]|rothaarig|roodharig|akage|赤毛'), HairColor.GINGER),
    (re.compile(r'blond|yellow|gold|honey|sandy|flaxen|champagne|\bgelb|\bgeel\b|\bjaune|amarill|giall[oa]|amarel|rubi[oa]\b|biond[oa]|lour[oa]\b|loir[oa]\b|kinpatsu|burondo|金髪|金'), HairColor.BLONDE),
    (re.compile(r'brunet|br[uü]nett|brown|chestnut|chocolate|braun|bruin|\bbrun[ea]?\b|bruno|bruna|marr[oó]n|marrone|castan|casta[nñ]|ch[aâ]tain|kastanie|moren[oa]|chapatsu|buraun|茶'), HairColor.BROWN),
    (re.compile(r'black|ebony|raven|schwarz|zwart|\bnoire?\b|negr[oa]|\bner[oa]\b|pret[oa]\b|kurokami|\bkuro|burakku|黒'), HairColor.BLACK),
    (re.compile(r'\bred|\brot\b|\brood\b|\broj[oa]\b|ross[oa]|vermelh|\brouge|赤'), HairColor.RED),
    (re.compile(r'\bgr[ae]y|silver|\bgrau|grijs|\bgris|grigi|cinza|grisalh|canos[oa]|ginpatsu|\bgin\b|silber|zilver|argent|plat[ae]ad|銀'), HairColor.GREY),
    (re.compile(r'white|wei[sß]|\bwit\b|blanc|bianc|branc|shiraga|白'), HairColor.WHITE),
    (re.compile(r'pink|fuchsia|magenta|rosa\b|\brose\b|roze'), HairColor.PINK),
    (re.compile(r'blue|\bblau|\bblauw|\bbleu|azul|azzurr|\bblu\b|青'), HairColor.BLUE),
    (re.compile(r'green|gr[uü]n|groen|\bvert|verde|緑'), HairColor.GREEN),
    (re.compile(r'hazel|haselnuss|hazelnoot|noisette|avellana|nocciola|avel[aã]'), HairColor.HAZEL),
    (re.compile(r'amber|bernstein|ambre|[aá]mbar|ambra'), HairColor.AMBER),
    (re.compile(r'purple|violet|lila|paars|viola|roxo|morad[oa]|紫'), HairColor.PURPLE),
    (re.compile(r'colou?r(?:ed|ful)?|dyed|tinted|various|multi|mixed|rainbow|neon|ombre'), HairColor.VARIOUS),
]

HAIR_COLOR_NONE = re.compile(r'unknown|bald|n/a|^none$|^no$|^-$')

def parse_hair_color(value):
    text = str(value or "").lower().strip()
    if not text or HAIR_COLOR_NONE.search(text):
        return None
    for pattern, color in HAIR_COLOR_MAP:
        if pattern.search(text):
            return color
    return HairColor.VARIOUS

EYE_COLOR_MAP = [
    (re.compile(r'hazel|haselnuss|hazelnoot|noisette|avellana|nocciola|avel[aã]'), EyeColor.HAZEL),
    (re.compile(r'amber|bernstein|ambre|[aá]mbar|ambra'), EyeColor.AMBER),
    (re.compile(r'\bgr[ae]y|silver|\bgrau|grijs|\bgris|grigi|cinza|grisalh|canos[oa]|ginpatsu|\bgin\b|silber|zilver|argent|plat[ae]ad|銀'), EyeColor.GREY),
    (re.compile(r'blue|\bblau|\bblauw|\bbleu|azul|azzurr|\bblu\b|青'), EyeColor.BLUE),
    (re.compile(r'green|gr[uü]n|groen|\bvert|verde|緑'), EyeColor.GREEN),
    (re.compile(r'black|ebony|raven|schwarz|zwart|\bnoire?\b|negr[oa]|\bner[oa]\b|pret[oa]\b|kurokami|\bkuro|burakku|黒'), EyeColor.BLACK),
    (re.compile(r'\bred|\brot\b|\brood\b|\broj[oa]\b|ross[oa]|vermelh|\brouge|赤'), EyeColor.RED),
    (re.compile(r'purple|violet|lila|paars|viola|roxo|morad[oa]|紫'), EyeColor.PURPLE),
    (re.compile(r'brunet|br[uü]nett|brown|chestnut|chocolate|braun|bruin|\bbrun[ea]?\b|bruno|bruna|marr[oó]n|marrone|castan|casta[nñ]|ch[aâ]tain|kastanie|moren[oa]|chapatsu|buraun|茶'), EyeColor.BROWN),
    (re.compile(r'colou?r(?:ed|ful)?|dyed|tinted|various|multi|mixed|rainbow|neon|ombre'), EyeColor.VARIOUS),
]

EYE_COLOR_NONE = re.compile(r'unknown|bald|n/a|^none$|^no$|^-$')

def parse_eye_color(value):
    text = str(value or "").lower().strip()
    if not text or EYE_COLOR_NONE.search(text):
        return None
    for pattern, color in EYE_COLOR_MAP:
        if pattern.search(text):
            return color
    return EyeColor.VARIOUS

NEGATIVE_MARKS = re.compile(r'^(?:none|no|n/?a|nil|unknown|0)\b|^-$')

def parse_marks(value):
    text = str(value or "").strip()
    if not text:
        return None
    lowered = text.lower().strip(" .")
    if NEGATIVE_MARKS.match(lowered):
        return False
    return True
         
# https://www.ncbi.nlm.nih.gov/books/NBK541070/
def calculate_bmi(performer):
    if performer.bmi < 1:
        return None
    elif performer.ethnicity.title() == 'Asian':
        if performer.bmi < 16.5:
            return BodyMassIndex.SEVERELY_UNDERWEIGHT
        elif performer.bmi < 18.5:
            return BodyMassIndex.UNDERWEIGHT
        elif performer.bmi < 23:
            return BodyMassIndex.HEALTHY
        elif performer.bmi < 25:
            return BodyMassIndex.OVERWEIGHT
        elif performer.bmi < 30:
            return BodyMassIndex.OBESE_CLASS_1
        elif performer.bmi < 35:
            return BodyMassIndex.OBESE_CLASS_2
        else:
            return BodyMassIndex.SEVERELY_OBESE
    else:
        if performer.bmi < 16.5:
            return BodyMassIndex.SEVERELY_UNDERWEIGHT
        elif performer.bmi < 18.5:
            return BodyMassIndex.UNDERWEIGHT
        elif performer.bmi < 25:
            return BodyMassIndex.HEALTHY
        elif performer.bmi < 30:
            return BodyMassIndex.OVERWEIGHT
        elif performer.bmi < 35:
            return BodyMassIndex.OBESE_CLASS_1
        elif performer.bmi < 40:
            return BodyMassIndex.OBESE_CLASS_2
        else:
            return BodyMassIndex.SEVERELY_OBESE


# Shape Calculation References:
#  https://en.wikipedia.org/wiki/Female_body_shape#FFIT_for_Apparel_measurements
#  https://scholarsbank.uoregon.edu/xmlui/bitstream/handle/1794/25863/2022sokolowski.pdf?sequence=1&isAllowed=y
def calculate_shape(performer):

    shapes = []
    if not performer.bust or not performer.waist or not performer.hips:
        return shapes

    bust_hips = performer.bust - performer.hips
    bust_waist = performer.bust - performer.waist
    hips_bust = performer.hips - performer.bust
    hips_waist = performer.hips - performer.waist
    
    hips_over_waist = performer.hips/performer.waist # highip/waist

    # bust to waist ratio close to 1 with a small waist
    if bust_hips <= 1 and hips_bust < 3.6 and (9 <= bust_waist or 10 <= hips_waist):
        shapes.append(BodyShape.HOURGLASS)

    # If (hip-bust) ≥ 3.6 and (hip-bust) < 10, then if (hip-waist) ≥ 9, then if (high hip/waist) < 1.193 
    # hourglass with more defined waist
    if 3.6 <= hips_bust and hips_bust < 10 and 9 <= hips_waist and hips_over_waist < 1.193:
        shapes.append(BodyShape.BOTTOM_HOURGLASS)

    # hourglass with more defined bust
    if 1 < bust_hips and bust_hips < 10 and 9 <= bust_waist:
        shapes.append(BodyShape.TOP_HOURGLASS)

    # spoon: hips greater than bust, triangle with smaller waist
    if 2 < hips_bust and 7 <= hips_waist and 1.193 < hips_over_waist:
        shapes.append(BodyShape.SPOON)
    
    # triangle small bust large hips with larger/tapered waist
    if 3.6 <= hips_bust and 0 <= hips_waist < 9 or bust_waist < 0 and 0 <= hips_waist:
        shapes.append(BodyShape.TRIANGLE)

    if 3.6 <= bust_hips and bust_waist < 9:
        shapes.append(BodyShape.INVERTED_TRIANGLE)

    if hips_bust < 3.6 and bust_hips < 3.6 and 0 <= bust_waist < 9 and 0 <= hips_waist < 10:
        shapes.append(BodyShape.RECTANGLE)
    
    if hips_waist < 0 and bust_waist < 0:
        shapes.append(BodyShape.DIAMOND)
    
    if hips_waist < 0 and 0 <= bust_waist:
        shapes.append(BodyShape.OVAL)

    return shapes

# SEE: https://en.wikipedia.org/wiki/Bra_size#The_meaning_of_cup_sizes_varies
# "cup size approximates the difference between the Over-the-bust and band measurements in inches"
# index == bust band difference in inches
def get_bust_band_difference(cupsize):
    for difference, cup_enum in enumerate(BreastCup):
        if cup_enum.within_threshold(cupsize):
            return difference    
    raise Exception(f"could not identify cupsize '{cupsize}' add to 'BreastCup' enum")

# Approximates breasts weight in kg, derived from this chart https://i.imgur.com/QZBhze8.png
def approximate_breast_weight(bust_band_diff):
    if not bust_band_diff:
        return 0
    bust_band_diff -= 1 
    # 3 Degree Polynomial Trendline
    weight_lb = 0.765 + 0.415 * bust_band_diff + -0.0168 * bust_band_diff ** 2 + 0.00247 * bust_band_diff ** 3
    return weight_lb * 0.453

def get_tag_classes():
    import sys, inspect
    tag_classes = []
    for _, cls in inspect.getmembers(sys.modules[__name__], inspect.isclass):
        if cls in [StashTagEnum, StashTagEnumComparable]:
            continue
        if issubclass(cls, StashTagEnum):
            tag_classes.append(cls)
    return tag_classes
