# Wind project rules

## Current scope
- Project: E:/UnityHub/Wind; Unity 6000.6.7f1; HDRP 17.6.0.
- Current workflow: WindManager -> VegetationController -> Shaders&Materials/Wind.shader -> TreeWind.hlsl.
- Earlier WindTest.shader/URP notes are historical; current source is Shaders&Materials/Wind.shader. Do not infer rendering validation from file names or compilation.
- The original URP_Shaders project is a reference and must not be changed as part of cleanup.

## Layout
- Scripts/: WindManager.cs, VegetationController.cs and SpringValue.cs. VegetationController reads modelJson.bakeMin/bakeSize and sends _HWBakeMin/_HWBakeSize to the material at Start. Bamboo_D bounds are converted by 0.01 to match imported mesh units; the test mesh retains its original units.
- Old HierarchyWindAssembler and offline generation tools are archived under Archive/WindGeneration-20261108-080739; they are not active editor tools.
- Shaders&Materials/: Wind.shader, TreeWind.hlsl and Wind.mat.
- Materials/: WindTest.mat.
- Models/: FBX, native Mesh and source JSON. They are different representations, not interchangeable duplicates.
- Textures/: baked EXR and native data texture.
- Tools/: the three retained offline Blender/Python generation and inspection tools.
- Do not recreate Runtime, Experiments, HierarchyWind, GeneratedColorTexture, old demo Prefabs or Documentation wrappers.
- The user requested removal of old documentation. Keep cleanup records outside Assets in Archive/WindLegacy-2026-11-07.

## Asset and code boundaries
- Preserve .meta GUIDs and serialized references. Prefer AssetDatabase operations.
- Do not modify unrelated assets, package files or project settings.
- Do not change wind algorithms, shader graph connections or scene bindings during cleanup.
- Keep editor-only C# under Editor; retain runtime class/namespace identities.
- Preserve authored object-space Pivot/Weight in vertex Color RGB/A. Decode Pivot using bake bounds.
- Legacy one-column texture stores normalized Tip RGB by native Mesh vertex index; current Wind.shader does not consume this texture.
- If using the legacy texture workflow, Mesh vertex order must match texture rows. Validate coordinates and vertex colors before replacing the current Mesh with an FBX Mesh.
- Existing generated Mesh/data should not be overwritten automatically by the generator.
- Validate compile status and asset references after changes. Compilation is not proof of correct rendering or performance.
## Confirmed authoring decisions (2026-11-15)
- User selected bamboo_d as the model for the upcoming vertex-color wind baking work. Selection is confirmed; baking/import/binding are not yet verified.
- User will author the vertex colors themselves and currently prefers Houdini. Explain the big picture first, then give detailed steps when requested.
- Current encoding: vertex RGB = normalized object-space branch pivot; A = branch weight. Encoding and decoding must use the same bounds and coordinate system.


## Bamboo leaf appearance diagnosis (2026-11-25)
- User is authoring Vegetation_Trunk/Vegetation_Branch in ASE to match original Bamboo_D appearance while retaining wind. Original materials: Bamboo_A (HDRP/LitTessellation), Bamboo_Leaf_A (HDRP/Lit).
- Live Unity material inspection confirmed BNM and Thickness textures are assigned; older disk YAML omitted unsaved bindings. BNM is imported as a normal map, sampled with UV0 and unpacked once correctly.
- Temporary rendering comparisons: neutral Bent Normal still red; BambooLeaves diffusion profile alone still red; disabling both SSS and transmission while retaining BNM made leaves green. Issue narrowed to scattering/transmission path, exact cause not yet isolated. Shader restored byte-for-byte after tests; no permanent shader fix applied. Evidence: Assets/Screenshots/bamboo_neutral_bnm.png, bamboo_profile_focused.png, bamboo_no_sss.png.
- BambooLeaves is a Diffusion Profile asset at Assets/SampleSceneAssets/Settings/DiffusionProfiles/BambooLeaves.asset. Current saved graph has DiffusionProfile=0; connect ASE Diffusion Profile node to use asset. Smoothness currently uses MaskMap B instead of original A, a separate mismatch.


- Noise diagnosis follow-up: user switched Vegetation_Branch to Unlit. Actual graph still routed (Noise,0,0) to Emission and constant gray to Color. Controlled test changed only Color to Noise.xxx and Emission to zero; clear spatial noise appeared with existing world XZ sampling and parameters. Original shader restored byte-for-byte afterward. Screenshot: Assets/Screenshots/bamboo_unlit_noise_color_test.png. Runtime parameter mismatch was considered but not established; do not report it as cause.

