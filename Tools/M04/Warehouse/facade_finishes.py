"""Exterior finishes shared by the Blender exporter and UE editor.

Names are deliberately distinct from steel, concrete and wood. Those original
finishes are also assigned to furniture, sidewalks, equipment and lettering.
The tinted map averages include import_station's 71% pigment multiplier.
"""


def finishes(finish):
    return {
        "face_concrete":finish("cfcdc5",.82,texture="Face_cast"),
        "face_ashlar":finish("c69771",.87,texture="Face_stone"),
        "face_steel":finish("525d69",.48,.79,texture="Face_metal"),
        "face_zinc":finish("f5fbfb",.44,.76,texture="Face_metal"),
        "face_wood":finish("cfa777",.74,texture="Face_timber"),
    }


def brick_finishes(finish):
    return {
        "kiln":finish("f5d9c8",.88,texture="NY_brick"),
        "limewash":finish("bacbd8",.85,texture="NY_brick"),
    }
