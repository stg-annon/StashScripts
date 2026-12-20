from body_tags import *

# Log level will skip logging lower levels
log_level = 'INFO'

# Comment out tags you dont want in Stash
TAGS_TO_USE = (
    # PBCError,
    BodyShape,
    BodyType,
    BreastSize,
    ButtSize,
    BreastCup,
    HeightType,
    HipSize,
    BodyMassIndex,
    HairColor,
    EyeColor,
    Tattoos,
    Piercings,
)

# When True, managed tags are only removed from a performer when the calculation
# produces a replacement tag of the same kind. Manually set tags are kept if the
# performer would not get a calculated tag of that kind.
ONLY_REMOVE_RECALCULATED_TAGS = False