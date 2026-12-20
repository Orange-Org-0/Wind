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


## Vorticle 风源管理（2026-12-20）

- [VorticleManager](Scripts/VorticleManager.cs) 创建和释放 Buffer。Vorticle 的 position、size、strength、Axis、sourceID 共 48 字节，与 [Vorticle.compute](Scripts/Vorticle.compute) 保持一致。VFXType 保留供只读可视化。容量由 VorticleCapacity 控制，当前 16。OnEnable 统一绑定四个 Buffer 和 Capacity，管理器独占该 Kernel 的绑定。KillSourceIDs 固定容量，RequestKill 按 sourceID 去重，每次 LateUpdate 前最多接受 16 个不同 ID，超出的请求警告并丢弃。每帧最多 Dispatch 一次。
- RequestSpawn(Vorticle) 和 RequestKill(int) 只入队。Inspector 的 Spawn 按钮提交当前参数，Kill 按钮逐项提交面板 ID，保留输入供重复测试。编辑列表不会提交。仅 LateUpdate 调用 UpdateVorticles() 上传非空请求并 Dispatch，停用时清空队列并释放资源。
- 单 GPU 线程先按 sourceID 删除旧项，用末尾存活项补空位，再按请求顺序加入新项，超过剩余容量的请求丢弃。索引不稳定。同批同 ID 可重新生成。AliveCount 只在初始化时清零，此后由 GPU 持续维护。
- Shader 绑定 _VorticleBuffer 和 _AliveCount。VFX 消费者可从 Active.VorticleBuffer、Active.AliveCount 获取引用，管理器重新启用后需重绑。只读 [0, AliveCount[0])。Inspector 可选 Visualizer 引用场景 VisualEffect，Manager 在 OnEnable 绑定 VorticleBuffer 和 AliveCount，OnDisable 在释放前 ResetOverride。VorticleEmitter.vfx 已改作只读显示，旧 CollectVorticles 和 KillVorticles 不参与。

- [VisualizeVorticle](Scripts/VisualizeVorticle.hlsl) 用于世界空间 Update Particle 的 Custom HLSL。传入 VorticleBuffer、AliveCount 和uint bufferIndex（单次生成 16 个粒子时可直接接 spawnIndex）。单位直径球按 2 × size 显示，空槽缩为 0，粒子保留。已在隔离工程检查端口并通过 GPU 数值测试，已用该 Graph 在隔离 HDRP 工程验证属性和管理器启停。原场景显示待验证。
### Vorticle 未来扩展

- 当前仅支持生成和按 sourceID 成组删除。若需要 Vorticle 在生成后跟随 Source 移动，再设计位置、Axis、size、strength 的持续更新方式。
- 若一个 Source 生成多个 Vorticle，先区分整组跟随和单个更新。sourceID 只能定位组，删除补位会改变 Buffer 下标。需要单独更新时再考虑稳定标识。
- 若以后需要 Vorticle 脱离 Source 独立传播，再明确由谁更新状态、Source 禁用后是否保留以及何时销毁。以上均为待评估场景，暂不新增字段、接口或 Buffer。
