"""Installed generators: one place for entry points, environments and mandatory flags.

Everything a sub-agent would otherwise have to rediscover — required CLI flags,
weight locations, working-directory conventions, per-tool GPU footprint — lives
here instead of in prose. Sub-agents call `src/generate.py`, which applies this
spec; the vendor `README.kangti.md` files document install provenance only.
"""
import os
from pathlib import Path

from runtime import cache_environment


RF_STAGES = ("rfdiffusion", "proteinmpnn", "rf2", "qvextract", "qvscorefile")


def prepare_iggm(root, work, directory, stage):
    """IgGM resolves weights as os.getcwd()/checkpoints, so pin that path."""
    weights = Path(work) / "checkpoints"
    expected = Path(root) / "assets/models/iggm/checkpoints"
    if not weights.exists():
        weights.symlink_to(expected, target_is_directory=True)
    if weights.resolve() != expected.resolve():
        raise ValueError("workspace checkpoints must reference the installed IgGM weights")


PREPARE = {"iggm": prepare_iggm}


TOOLS = {
    "boltzgen": {
        "entry": ["assets/envs/boltzgen/bin/boltzgen"],
        "capability": "全原子 binder 生成；nanobody-anything 协议原生支持 VHH，五段冒烟已验证",
        "environment": {},
        "gpu_memory_mb": 24000,
        "defaults": {"*": [["--cache", "{root}/assets/models/boltzgen"]],
                     "run": [["--use_kernels", "false"]]},
        "requires": ["assets/models/boltzgen"],
        "notes": ["--use_kernels false 必带：cuequivariance 与 torch 2.7 内部 API 不兼容，开了在 design 步骤炸",
                  "--cache 每个子命令都要带（含 check）；出现下载行为即说明没配对，权重已本地固化"],
    },
    "bindcraft2": {
        "entry": ["assets/envs/bindcraft2/bin/bindcraft"],
        "capability": "AF2 hallucination + ProteinMPNN；VHH 格式与表位聚焦（forced_targeting）原生支持",
        "environment": {"BINDCRAFT_AF2_PARAMS": "{root}/assets/models/bindcraft2/alphafold"},
        "gpu_memory_mb": 24000,
        "defaults": {},
        "requires": ["assets/sources/bindcraft2/settings.vhh.template.json",
                     "assets/models/bindcraft2/alphafold"],
        "notes": ["settings.json 从 assets/sources/bindcraft2/settings.vhh.template.json 复制，只改 <> 占位",
                  "不要加 BindCraft1 风格的 binder_chain/target_chain/binder_scaffold；targets[].chains 才是 PDB 链字母"],
    },
    "rfantibody": {
        "entry": ["assets/envs/rfantibody/bin/rfdiffusion"],
        "capability": "RFdiffusion 抗体微调版；VHH/scFv 原生，骨架→CDR 序列→RF2 复折三段链",
        "environment": {"RFANTIBODY_WEIGHTS": "{root}/assets/models/rfantibody"},
        "gpu_memory_mb": 16000,
        "defaults": {"rfdiffusion": [["-e", "hydra.run.dir={directory}/hydra/rfdiffusion"],
                                     ["--no-trajectory"]],
                     "rf2": [["-e", "hydra.run.dir={directory}/hydra/rf2"]]},
        "requires": ["assets/models/rfantibody",
                     "assets/sources/rfantibody/scripts/examples/example_inputs/h-NbBCII10.pdb"],
        "notes": ["--stage 选 rfdiffusion/proteinmpnn/rf2/qvextract/qvscorefile，入口自动切到对应 CLI",
                  "-e hydra.run.dir=<step>/hydra/<stage> 已自动补：hydra 默认写 cwd，漏了会在只读挂载上炸",
                  "产物是 quiver(.qv) 数据库，不是散装 PDB；用 qvextract/qvscorefile/qvls 取结果"],
    },
    "germinal": {
        "entry": ["assets/envs/germinal/bin/python", "assets/sources/germinal/run_germinal.py"],
        "capability": "AF2 梯度幻觉 + AbLang 引导 + AbMPNN 重设计 + Chai-1 过滤；VHH 原生、表位定向",
        "environment": {"CHAI_DOWNLOADS_DIR": "{root}/assets/models/germinal/chai/downloads",
                        "MPLBACKEND": "Agg", "HYDRA_FULL_ERROR": "1"},
        "gpu_memory_mb": 20000,
        "defaults": {},
        "requires": ["assets/models/germinal/chai/downloads"],
        "notes": ["venv 的 bin/python 依赖 python 3.12，只能在容器内跑（远程宿主只有 3.10）",
                  "生产配置用 assets/sources/germinal/configs/run/vhh_pdl1.yaml，不要用冒烟的缩短版调度"],
    },
    "iggm": {
        "entry": ["assets/envs/iggm/bin/python", "assets/sources/iggm/design.py"],
        "capability": "抗原-抗体/纳米抗体共设计：结构预测 / inverse_design / CDR 重设计",
        "environment": {},
        "gpu_memory_mb": 12000,
        "defaults": {},
        "cwd": "workspace",
        "requires": ["assets/models/iggm/checkpoints"],
        "notes": ["权重按 os.getcwd()/checkpoints 读，工作目录的软链由入口自动创建（运行目录固定为 workspace）",
                  "解释器自带于 assets/envs/iggm/_python310/（uv standalone cpython-3.10.20 拷入）——"
                  "镜像里没有 python3.10，入口不能指向宿主 $HOME",
                  "epitope 残基号从 1 起、按抗原链顺序数",
                  "--relax 需要 PyRosetta，未装；放松统一走 kangti 的 reward/几何管线"],
    },
    # mber 暂时停用（2026-10-14）：入口已修好，但每条 trajectory 都重新加载 ESMFold/ESM2，
    # 24GB 卡连第二条都装不下；唯一跑完的那条 i_ptm 只有 0.14–0.38，远低于它自己的 0.70
    # 过滤器。恢复时把下面这块解注释即可（解释器已就位 assets/envs/mber/_python312/）。
#     "mber": {
#         "entry": ["assets/envs/mber/bin/mber-vhh"],
#         "capability": "多模型 ensemble 重设计；入口已修，冒烟待重跑",
#         "environment": {"XLA_PYTHON_CLIENT_PREALLOCATE": "false",
#                         "XLA_PYTHON_CLIENT_MEM_FRACTION": "0.35",
#                         "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"},
#         "gpu_memory_mb": 24000,
#         "defaults": {},
#         "requires": ["assets/models/mber"],
#         "notes": ["固化副本默认 folding 已切成 esmfold（NBB2 权重被墙）",
#                   "解释器自带于 assets/envs/mber/_python312/（uv standalone cpython-3.12.13 拷入）——"
#                   "容器只挂项目目录，解释器落在 .local 或 conda 里都不可见",
#                   "XLA_PYTHON_CLIENT_PREALLOCATE=false 必带：默认预分配与在跑任务争抢，会让 CLI 挂住",
#                   "需整卡空闲：环境常驻 ~16GB，与任何 AF3 同卡即 OOM；gpu_memory_mb 按整卡设"],
#     },
}


def entry(root, tool, stage=None):
    spec = TOOLS[tool]
    if stage:
        if tool != "rfantibody" or stage not in RF_STAGES:
            raise ValueError("Stage is only supported for RFantibody")
        parts = [f"assets/envs/rfantibody/bin/{stage}"]
    else:
        parts = spec["entry"]
    argv = [str(Path(root) / part) for part in parts]
    if any(not Path(part).is_file() for part in argv):
        raise FileNotFoundError(f"Installed entry missing: {argv}")
    return argv


def validate(root, tool):
    missing = [p for p in TOOLS[tool].get("requires", []) if not (Path(root) / p).exists()]
    if missing:
        raise FileNotFoundError("Installed generator assets missing: " + ", ".join(missing))


def _provided(flag, arguments):
    return any(a == flag or a.startswith(flag + "=") for a in arguments)


def command(root, tool, arguments, stage=None, directory=None):
    """Entry point plus mandatory flags the sub-agent must not have to remember."""
    arguments = [str(a) for a in arguments]
    subcommand = stage or (arguments[0] if arguments else "")
    defaults = TOOLS[tool].get("defaults", {})
    tokens = list(defaults.get("*", [])) + list(defaults.get(subcommand, []))
    values = {"root": str(root), "directory": str(directory or "")}
    for group in tokens:
        rendered = [part.format(**values) for part in group]
        if not _provided(rendered[0], arguments):
            arguments = arguments + rendered
    return entry(root, tool, stage) + arguments


def prepare(root, work, directory, tool, stage):
    hook = PREPARE.get(tool)
    if hook:
        hook(root, work, directory, stage)


def cwd(tool, workspace, directory):
    return Path(workspace) if TOOLS[tool].get("cwd") == "workspace" else Path(directory)


def environment(root, tool, gpu_uuid):
    env = os.environ.copy()
    # Scientific environments have incompatible numpy/JAX stacks.
    for key in ("PYTHONPATH", "PYTHONHOME", "LD_LIBRARY_PATH", "VIRTUAL_ENV"):
        env.pop(key, None)
    env.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
               CUDA_VISIBLE_DEVICES=gpu_uuid, PYTHONDONTWRITEBYTECODE="1",
               XLA_PYTHON_CLIENT_PREALLOCATE="false", JAX_PLATFORMS="cuda",
               OMP_NUM_THREADS="4", OPENBLAS_NUM_THREADS="4")
    cache_environment(env, root)
    env.update({k: v.format(root=root) for k, v in TOOLS[tool]["environment"].items()})
    bindir = Path(root) / "assets/envs" / tool / "bin"
    env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
    return env
