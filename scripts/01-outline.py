# -*- coding: utf-8 -*-
"""第2步：内容专家团 prompt 生成器 —— 按配置的人设生成专家 prompt，交给 AI 执行"""
import os, json
from common import BASE, cfg, step_banner, ask_continue

def main():
    topic = cfg("step1_主题.topic")
    audience = cfg("step1_主题.targetAudience")
    duration = cfg("step1_主题.totalDurationTarget")
    sections = cfg("step2_内容.sectionCount")
    sec_persona = cfg("step2_内容.expertPersona")
    writer_persona = cfg("step2_内容.writerPersona")
    data_sources = cfg("step2_内容.dataSources", [])

    step_banner(2, "内容专家团",
        "生成内容专家+编剧的 prompt，联网核实数据，产出大纲+口播",
        "看内容大纲、口播样例、数据核实清单",
        "step2_内容的专家人设、段落数、数据来源、口播风格")

    sec_prompt = f"""你是{sec_persona}。请为《{topic}》科普动画提供权威内容大纲。
受众：{audience}，时长约{duration}秒，{sections}个段落。
每段给出：主题、核心知识点、建议秒数、1句14字内金句。
涉及数据时从这些机构官方原文核实：{json.dumps(data_sources, ensure_ascii=False)}
纪律：数字必须有原文出处，未核实留"数据待填入"占位，禁止编造。
输出中文结构化JSON。"""

    writer_prompt = f"""你是{writer_persona}。基于内容大纲，为《{topic}》写逐句口播稿。
语速约4字/秒，总时长{duration}秒，总字数约{duration*4}字。
每句4-12秒，口语化、有画面感，数据引用口播友好。
输出JSON：lines:[{{start,end,narration,scene}}]。"""

    # 素材专家提示词（爸爸定制：素材优先 + 3D角色）
    asset_prompt = (
        "你是素材收集专家团（专业素材总监/摄影师/3D角色设计师群体）。"
        "铁律1【素材优先】：凡是能用素材表达的，一律用素材，禁止把语义直接用文字写在画面上——"
        "如'凌晨两点半'用深夜机房/时钟素材图，'黑客攻击'用攻击可视化素材，'警报'用警示灯素材；"
        "只有字幕条和数据数值本身允许用文字。"
        "铁律2【3D角色】：讲解人物/主角必须找网络上的3D动画人物素材（3d character render/3d avatar），"
        "禁止手画SVG简笔画角色；透明背景PNG优先；找不到才允许程序化绘制并注明原因。"
        "按分镜元素清单逐场找素材，实测亮度/色相/宽高比，审美专家团+总导演审核，驳回重找。"
    )

    out = os.path.join(BASE, "config", "expert-prompts.json")
    json.dump({"security": sec_prompt, "writer": writer_prompt, "asset": asset_prompt},
              open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"专家 prompt 已生成：{out}")
    print("\n【内容专家 prompt 预览】\n" + sec_prompt[:400] + "...")
    ask_continue(2)

if __name__ == "__main__":
    main()
