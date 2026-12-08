// Alt text for every figure placed in the decks, keyed by file name. pptxgenjs otherwise stores
// the image's full local path as its description, which screen readers read aloud.
module.exports = {
  "retention_heatmap.png":
    "Heatmap of retention at T3 for ten feature families and seven paraphrasers. Meaning is the most retained row for every LLM paraphraser; style families sit near or below zero.",
  "attribution_decay.png":
    "Two line charts of 7-way attribution macro-F1 from T0 to T3, one per attribution model. Every paraphraser drops sharply at T1; ChatGPT falls closest to the chance line.",
  "retention_by_source.png":
    "Three line charts of attribution recall by true source under ChatGPT, PaLM2 and DIPPER. OpenAI text stays attributable under ChatGPT and PaLM text under PaLM2 while other sources fall.",
  "paraphraser_confusion.png":
    "Confusion matrix for naming the paraphraser from style features alone. ChatGPT, DIPPER and Pegasus-full are recognised best; the DIPPER and Pegasus settings are confused with their siblings.",
  "synthesis.png":
    "Two panels from T0 to T3 under ChatGPT. Left: meaning, named entities, style and attribution all fall. Right: the share of texts carrying the paraphraser's identity rises.",
  "confusion_chatgpt.png":
    "Two confusion matrices of source attribution, on the originals and after three ChatGPT rounds. After paraphrasing, most texts from every source are attributed to OpenAI.",
  "human_detection_decay.png":
    "Two line charts of the share of human-written texts still labelled Human from T0 to T3, per paraphraser. The share drops most at T1 and changes little afterwards.",
  "pegasus_slight_vs_full.png":
    "Bar chart of entity Jaccard, recall and precision for Pegasus slight versus full. Full rewriting lowers recall far more than precision.",
  "pegasus_slight_vs_full_ci.png":
    "Bar chart with confidence intervals of entity Jaccard, recall and precision for Pegasus slight versus full. Full rewriting lowers recall far more than precision.",
  "identity_trajectory_pca.png":
    "Three PCA scatter plots of style space for ChatGPT, PaLM2 and DIPPER, showing human documents moving from T0 to T3 against LLM-written originals.",
  "pos_depth_shift.png":
    "Bar charts of part-of-speech share changes from T0 to T3 and mean dependency-tree depth per paraphraser. Each paraphraser shifts the mix in its own direction.",
};
