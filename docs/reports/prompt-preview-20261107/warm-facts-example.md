# cep164-ntd 前轮事实

已有结果不计为本轮新增。全部候选/结构/评价可通过 lab show results 查询；其他已授权的同靶点经验通过 lab show history 查询。

实验结论和笔记是 Agent 原始解释，按需读取，不自动当作已验证事实继承。

```json
{
  "summary": {
    "campaign": "campaign-0f5ce3b1f7134884",
    "target": "cep164-ntd",
    "site": "cep164-ntd-vhh-exploration",
    "ruleset": "v4",
    "contract_sha256": "b66f0e50bd188555d3cbeba3e44fedb9d65e45a43e3b1004a9465bd172600da6",
    "seed": {
      "candidate_id": "cand-a41278208098164ec230abf6",
      "structure_id": "struct-40c87d43941b4f63"
    },
    "objects": {
      "candidate": 181,
      "structure": 207,
      "experiment": 3,
      "job": 120,
      "evaluation": 206,
      "note": 25,
      "candidate_set": 143
    },
    "verdicts": {
      "pass": 82,
      "fail": 124
    },
    "unique_pass_candidates": 65,
    "unique_evaluated_candidates": 181,
    "incomplete_candidates": 0,
    "pass_rate": 0.35911602209944754,
    "input_integrity": {
      "affected_evaluation_ids": [],
      "unaffected_unique_pass_candidates": 65
    },
    "effective_pass_sequences": 1.19,
    "job_execution": {
      "succeeded": 117,
      "failed": 3
    },
    "failed_rules": {
      "interface_shape_comp": 13,
      "pdockq2": 101,
      "external_plddt": 63,
      "external_iptm": 99,
      "external_ptm": 100,
      "external_pae": 83,
      "ipsae": 84,
      "surface_hydrophobicity": 10
    },
    "operation_wall_seconds": {
      "evaluate.v4": 9911.126,
      "generate.boltzgen": 308.982,
      "generate.iggm": 170.661,
      "generate.mpnn": 91.519,
      "structure.repack": 907.514,
      "generate.germinal": 1823.304,
      "inspect.input": 34.055
    }
  },
  "examples": [
    {
      "candidate_id": "cand-1bf9f3f09221d4a0a69a3200",
      "structure_id": "struct-2227caa0875545dd",
      "verdict": "pass",
      "failed_rules": [],
      "metrics": {
        "binder_near_hotspot": true,
        "cdr3_hotspot_contacts": 3,
        "clashes": 0,
        "external_iptm": 0.83,
        "external_pae": 5.6063,
        "external_plddt": 0.8776,
        "external_ptm": 0.85,
        "interface_hbonds": 17.0,
        "interface_hydrophobicity": 42.86,
        "interface_shape_comp": 0.63,
        "ipsae": 0.7261,
        "pdockq2": 0.2763,
        "percent_interface_cdr": 0.6429,
        "sc_rmsd": 2.59,
        "surface_hydrophobicity": 0.39
      },
      "input_issue": null
    },
    {
      "candidate_id": "cand-fa2b472c6e1b477d77c4e8e7",
      "structure_id": "struct-934e85fb3dfd4c1c",
      "verdict": "pass",
      "failed_rules": [],
      "metrics": {
        "binder_near_hotspot": true,
        "cdr3_hotspot_contacts": 4,
        "clashes": 0,
        "external_iptm": 0.81,
        "external_pae": 5.1641,
        "external_plddt": 0.8865,
        "external_ptm": 0.85,
        "interface_hbonds": 19.0,
        "interface_hydrophobicity": 42.86,
        "interface_shape_comp": 0.66,
        "ipsae": 0.6567,
        "pdockq2": 0.3283,
        "percent_interface_cdr": 0.6286,
        "sc_rmsd": 3.28,
        "surface_hydrophobicity": 0.4
      },
      "input_issue": null
    },
    {
      "candidate_id": "cand-3d76bfbad848a7201b92900b",
      "structure_id": "struct-a5060717deed4a35",
      "verdict": "pass",
      "failed_rules": [],
      "metrics": {
        "binder_near_hotspot": true,
        "cdr3_hotspot_contacts": 4,
        "clashes": 0,
        "external_iptm": 0.84,
        "external_pae": 5.0681,
        "external_plddt": 0.8893,
        "external_ptm": 0.85,
        "interface_hbonds": 14.0,
        "interface_hydrophobicity": 46.88,
        "interface_shape_comp": 0.64,
        "ipsae": 0.7004,
        "pdockq2": 0.3372,
        "percent_interface_cdr": 0.6562,
        "sc_rmsd": 3.43,
        "surface_hydrophobicity": 0.38
      },
      "input_issue": null
    },
    {
      "candidate_id": "cand-2181a117371bac8088a659fb",
      "structure_id": "struct-5ec107685322490d",
      "verdict": "fail",
      "failed_rules": [
        "interface_shape_comp"
      ],
      "metrics": {
        "binder_near_hotspot": true,
        "cdr3_hotspot_contacts": 4,
        "clashes": 0,
        "external_iptm": 0.85,
        "external_pae": 5.1131,
        "external_plddt": 0.8884,
        "external_ptm": 0.86,
        "interface_hbonds": 13.0,
        "interface_hydrophobicity": 45.45,
        "interface_shape_comp": 0.59,
        "ipsae": 0.7597,
        "pdockq2": 0.3316,
        "percent_interface_cdr": 0.6061,
        "sc_rmsd": 2.55,
        "surface_hydrophobicity": 0.38
      },
      "input_issue": null
    },
    {
      "candidate_id": "cand-93990c15692a104c72223623",
      "structure_id": "struct-6d6922c9ce2b43bd",
      "verdict": "fail",
      "failed_rules": [
        "pdockq2"
      ],
      "metrics": {
        "binder_near_hotspot": null,
        "cdr3_hotspot_contacts": null,
        "clashes": null,
        "external_iptm": 0.78,
        "external_pae": 6.0146,
        "external_plddt": 0.8785,
        "external_ptm": 0.82,
        "interface_hbonds": null,
        "interface_hydrophobicity": null,
        "interface_shape_comp": null,
        "ipsae": 0.6204,
        "pdockq2": 0.2232,
        "percent_interface_cdr": null,
        "sc_rmsd": null,
        "surface_hydrophobicity": null
      },
      "input_issue": null
    },
    {
      "candidate_id": "cand-647f3bddab8ed685bfea0b0b",
      "structure_id": "struct-ca440d47c3264507",
      "verdict": "fail",
      "failed_rules": [
        "pdockq2",
        "external_iptm",
        "external_ptm"
      ],
      "metrics": {
        "binder_near_hotspot": null,
        "cdr3_hotspot_contacts": null,
        "clashes": null,
        "external_iptm": 0.71,
        "external_pae": 6.511,
        "external_plddt": 0.858,
        "external_ptm": 0.79,
        "interface_hbonds": null,
        "interface_hydrophobicity": null,
        "interface_shape_comp": null,
        "ipsae": 0.435,
        "pdockq2": 0.187,
        "percent_interface_cdr": null,
        "sc_rmsd": null,
        "surface_hydrophobicity": null
      },
      "input_issue": null
    }
  ],
  "experiment_ids": [
    "exp-42186333caad469d",
    "exp-564fab8a5018485f",
    "exp-ff8180a67baa49cd"
  ],
  "note_ids": [
    "note-f833b772d1f64a11",
    "note-f6228e029e434fe9",
    "note-dab0998bc14743f3",
    "note-496bc6a98d4d4821",
    "note-cf4cd7c475754406",
    "note-d33ed76817f8429d",
    "note-101e5ba1369f4b08",
    "note-c81bccd675754ade",
    "note-13f1c75375164596",
    "note-c9e0a2cb4a2b455a",
    "note-f8c0ed7ad9c1442e",
    "note-badf375188ca4fb8",
    "note-5670842e3175422f",
    "note-f1827ba2cc824928",
    "note-4e7ccb30be304c11",
    "note-04549df8ac384dc7",
    "note-1ee9c22cb3d84b21",
    "note-e6fc00a7643d46e3",
    "note-98ec6c2ac4b248cd",
    "note-b8ed30469d7c478e",
    "note-76ae313031244a02",
    "note-904c823df4a143cb",
    "note-f1cc7cf64f554007",
    "note-41dadaee52b84ed7",
    "note-f6341ec16a294bf6"
  ]
}
```
