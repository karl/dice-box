# Dice box for the Bambu Lab A1 mini

V5 restores the original shallow thumb recess across both halves and removes the corner spikes. The lid's outer lip seats in the base and stops behind the grip. The flush seam stays centred.

![Closed V5 case](renders/V5-Closed.png)

[Open case](renders/V5-Open.png) · [Corner detail](renders/V5-Corner.png) · [3D previews for iPhone](renders/)

## V5 projects

Start with the [72 mm grip test](projects/V5_Grip_Test.3mf). Both halves print on one plate without magnets or pauses.

Choose the project that matches your eight magnets. Plate 1 is the base and plate 2 is the lid.

- [10 × 3 × 2 mm magnets](projects/Dice_Box_V5_10x3x2_Embedded.3mf)
- [10 × 4 × 2 mm magnets](projects/Dice_Box_V5_10x4x2_Embedded.3mf)

At 0.20 mm layer height, check the **base pause at 17.4 mm** and the **lid pause at 14.6 mm** in the sliced preview. The heights differ because of the stepped joint.

## Earlier projects and magnet tests

| Project | Plate 1 | Plate 2 | Expected pause |
|---|---|---|---|
| [Lip and scoop](projects/Lip_and_Scoop_Test.3mf) | Both 56 mm centre sections | — | None |
| [Magnet fit tests](projects/Magnet_Fit_Tests.3mf) | Two 10 × 3 × 2 mm coupons | Two 10 × 4 × 2 mm coupons | Layer 20, 4.0 mm |
| [V2 for 3 mm wide magnets](projects/Dice_Box_V2_10x3x2_Embedded.3mf) | Base | Lid | Layer 80, 16.0 mm |
| [V2 for 4 mm wide magnets](projects/Dice_Box_V2_10x4x2_Embedded.3mf) | Base | Lid | Layer 80, 16.0 mm |

## Printing

Open the 3MF as a project in Bambu Studio. The profile uses PLA, a 0.4 mm nozzle, 0.20 mm layers, three walls and 10% 3D honeycomb infill. Keep the diagonal orientation and print each full half separately. Check bed clearance, including any brim.

These are unsliced prototypes. Mesh and digital alignment checks have been run. Physical fit, closure force and slicer pause behaviour still need testing. The centre sections test local fit only. They cannot reveal binding along the whole case.

Check the pause in Preview before the first layer that bridges the cavities. Four magnets go in each half, with opposite poles facing up on the lid and base. Each pocket has 0.2 mm total clearance in each dimension. Ensure each magnet sits flat, secure and below the nozzle path before resuming. Keep loose magnets away from children and pets.

## Rebuilding V5

From the repository root, use Python with manifold3d, NumPy, SciPy and Pillow. The build uses the checked-in V2 meshes.

~~~sh
python3 build5.py
python3 check5.py
python3 packagev5.py
~~~

For optional previews, run `python3 mobile5.py` with usd-core installed and `blender -b --python studio5.py` for the PNG renders.

## Rebuilding earlier versions

Run from the repository root with Blender 4.3 and Python 3 with NumPy, SciPy and Pillow. The scripts overwrite their generated outputs. The original STL is in input/ and the A1 mini project template is in upload/.

~~~sh
blender -b --python v2build.py
python3 vcheck.py
blender -b --python fit.py
python3 packagev2.py
~~~

The V2 STLs in v2/ use 3 or 4 to indicate magnet width in millimetres. The earlier flat-rim version and magnet coupons can be regenerated with modify.py in Blender, then validate.py and make_projects.py in Python. Their STLs are in out/. STL files do not contain pauses.

## Credits

Based on [Cool D&D Dice-Set Container (Beginner Friendly)](https://makerworld.com/en/models/980387) by Nollva, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original A1 mini profile by Little Printy. Upstream designs [434601](https://www.printables.com/model/434601) and [428297](https://www.printables.com/model/428297). Polyhedral dice icons by Lonnie Tapscott via The Noun Project, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Changes include enclosed magnet pockets, placement and pause metadata, test pieces, the lip and scoop.
