# How Tvisha Skin Analysis Works
### A plain-English guide — no technical background required

---

## Table of Contents

1. [The Big Picture](#1-the-big-picture)
2. [What is Artificial Intelligence?](#2-what-is-artificial-intelligence)
3. [How the AI Learned to Read Skin](#3-how-the-ai-learned-to-read-skin)
4. [The Model: EfficientNet-B0](#4-the-model-efficientnet-b0)
5. [What Happens When You Upload a Photo](#5-what-happens-when-you-upload-a-photo)
6. [Understanding the Confidence Score](#6-understanding-the-confidence-score)
7. [The Grad-CAM Heatmap: Seeing What the AI Sees](#7-the-grad-cam-heatmap-seeing-what-the-ai-sees)
8. [The 8 Skin Conditions](#8-the-8-skin-conditions)
9. [How the Recommendations Work](#9-how-the-recommendations-work)
10. [What the AI Cannot Do](#10-what-the-ai-cannot-do)
11. [Glossary of Key Terms](#11-glossary-of-key-terms)

---

## 1. The Big Picture

Tvisha Skin is a web application that looks at a photograph of your skin and tells you which of 8 common skin conditions is most visible in that photo. It then explains its reasoning and gives personalised skincare advice.

Here is the entire journey in one sentence:

> You upload a photo → the AI analyses the visual patterns → it picks the most likely condition → it shows you what it focused on → it recommends ingredients and products.

That is all. The system never stores your photo, never shares it, and never connects to any external database. Everything happens in your browser session and is discarded when you leave the page.

---

## 2. What is Artificial Intelligence?

### The simple version

Artificial intelligence, in this context, means a computer program that has been taught to recognise patterns by looking at thousands of examples — the same way a child learns to recognise a dog by seeing many different dogs rather than by memorising a rulebook.

### How humans learn versus how AI learns

| Human child learning "cat" | AI learning "inflammatory acne" |
|---|---|
| Parent shows hundreds of cats | Engineers show thousands of acne photos |
| Child notices fur, ears, whiskers | AI notices redness, raised bumps, texture |
| Child can now spot a cat it has never seen | AI can now assess a photo it has never seen |

The AI does not follow a list of hand-written rules like "if the photo contains a red bump, it is acne." Instead it develops its own internal sense of what each condition looks like — a sense built entirely from examples.

### Why this matters for you

Because the AI learned from real photographs, it can handle real-world variation: different skin tones, lighting conditions, camera angles, and photo quality. It is not looking for a perfect textbook picture; it is looking for the same patterns it has seen before.

---

## 3. How the AI Learned to Read Skin

This phase is called **training**, and it happened before you ever used the app. Think of it as the AI going to school.

### Step 1 — Gathering the classroom material (the dataset)

A dataset of **4,286 skin photographs** was collected and organised into 8 folders, one for each condition. Every photo was already labelled by a human expert: "this photo shows blackheads," "this one shows redness," and so on.

These human labels are called **ground truth** — the known correct answers that the AI uses as its target.

### Step 2 — Splitting the material into lessons, practice tests, and a final exam

The 4,286 photos were divided into three groups:

| Group | Share | Purpose |
|---|---|---|
| **Training set** | 70% (~3,000 photos) | The AI studies these and adjusts itself |
| **Validation set** | 15% (~640 photos) | Checked after each lesson to catch overfitting |
| **Test set** | 15% (~640 photos) | Sealed envelope — only opened at the very end |

The test set is kept completely separate so we get an honest measure of how well the AI performs on photos it has truly never seen.

### Step 3 — Learning (one epoch at a time)

The AI sees the training photos in small batches of 32 at a time. For each batch it:

1. Makes a prediction ("I think this is acne")
2. Compares its prediction against the ground truth label
3. Measures how wrong it was (this measurement is called **loss**)
4. Adjusts its internal settings slightly to be less wrong next time

One full pass through all training photos is called an **epoch**. The model trains for up to 30 epochs, improving a little with each one.

### Step 4 — Early stopping

If the model's accuracy on the validation set stops improving for 8 consecutive epochs, training stops automatically. This prevents the model from **overfitting** — a problem where the AI memorises the training photos so precisely that it fails on new ones (like a student who memorises the textbook but cannot answer questions phrased differently).

### Step 5 — Saving the best version

The model's settings are saved every time it sets a new record on the validation set. The final saved file — `best_skin_model_8class.pth` — contains roughly 5 million internal numbers (called **weights**) that encode everything the AI learned.

---

## 4. The Model: EfficientNet-B0

### What is a neural network?

A neural network is a mathematical structure loosely inspired by the human brain. It is made of layers of simple calculations stacked on top of each other. Each layer transforms the photo a little, extracting more and more abstract information as it goes deeper.

Imagine peeling an onion:
- **Outer layers** notice basic things: edges, colours, brightness changes
- **Middle layers** combine those into shapes: bumps, pores, patches
- **Deep layers** recognise complex patterns: inflamed follicles, uneven pigment clusters

### What is EfficientNet-B0 specifically?

EfficientNet-B0 is a neural network architecture designed by Google in 2019. It was designed to be highly accurate while remaining small and fast — ideal for applications where you cannot wait seconds for a result.

The "B0" means it is the smallest model in the EfficientNet family. Despite its compact size, it was originally trained on **ImageNet** — a library of 1.2 million photos across 1,000 categories. This pre-training means the model already knows how to see the world in great detail before it ever sees a single skin photo.

### Transfer learning — standing on the shoulders of giants

We did not train EfficientNet-B0 from scratch. We took the pre-trained model and then re-trained only its final decision layer to recognise our 8 skin conditions instead of ImageNet's 1,000 categories. This technique is called **transfer learning**.

Analogy: imagine hiring a world-class photographer and teaching them the specific framing conventions of skin dermatology. They already know how to use a camera; they just need to learn the new subject matter. This is much faster than training someone from zero.

### The final decision layer

The original EfficientNet-B0 ends with a single layer that outputs 1,000 category scores. We replaced that layer with:

1. A **dropout layer** — randomly switches off 40% of the signals during training to prevent the model from relying too heavily on any single feature (this improves generalisation)
2. A **linear layer** — takes 1,280 input signals and maps them to exactly 8 output scores, one per skin condition

---

## 5. What Happens When You Upload a Photo

Here is exactly what the system does, in order, in the few seconds between you clicking "Analyse" and seeing your results.

### Stage 1 — Receiving the photo (< 1 ms)

Your browser sends the image file to the Flask web server. The file is read into memory as a stream of bytes. It is never written to disk.

### Stage 2 — Pre-processing (< 50 ms)

The model was trained on images of exactly 224 × 224 pixels with specific colour statistics. Your photo must be transformed to match:

1. **Resize** — the image is resized to 224 × 224 pixels
2. **Convert to numbers** — each pixel becomes three numbers (Red, Green, Blue), each between 0 and 1
3. **Normalise** — the numbers are adjusted using the average and spread of the ImageNet dataset so they fall in a range the model expects

### Stage 3 — Forward pass through the model (< 200 ms on CPU)

The prepared image travels through all the layers of EfficientNet-B0, one layer at a time. At the end, the model outputs 8 raw numbers — one for each condition. These numbers are called **logits** and they are not yet probabilities.

### Stage 4 — Converting scores to percentages (< 1 ms)

A mathematical function called **softmax** converts the 8 raw numbers into 8 percentages that add up to exactly 100%. Each percentage represents how strongly the model believes the photo belongs to that condition.

Example output after softmax:

| Condition | Score |
|---|---|
| Inflammatory Acne | **72.3%** ← winner |
| Blackheads | 11.4% |
| Redness | 7.8% |
| Whiteheads | 4.1% |
| … (4 others) | 4.4% total |

The condition with the highest score is the **predicted class**.

### Stage 5 — Grad-CAM heatmap generation (< 500 ms)

The system generates a visual explanation of *why* it chose that condition (explained in detail in Section 7).

### Stage 6 — Looking up recommendations (< 5 ms)

The predicted class name is used to look up a row in a spreadsheet of curated skincare advice. The matching row contains ingredients, products, and tips.

### Stage 7 — Rendering and returning the page (< 50 ms)

All results are assembled into the HTML page and sent back to your browser. Your photo is encoded as a data URI so it can be displayed without ever being stored on a server.

---

## 6. Understanding the Confidence Score

The confidence score is the percentage the model gave to its top prediction. Here is how to read it honestly.

### What it means

| Score range | What it means |
|---|---|
| **75% – 100%** | The visual features strongly and clearly match this condition. High confidence. |
| **50% – 74%** | A meaningful match, but the photo has some features that overlap with other conditions. Moderate confidence — review all 8 scores. |
| **Below 50%** | The model is genuinely uncertain. The top prediction is still the most likely, but only marginally. Treat all scores as informative, not definitive. |

### What it does NOT mean

A 72% confidence score does **not** mean "there is a 72% chance you have this condition." It means the AI assigned 72% of its total certainty to this condition relative to the other 7 options.

The model has never been trained to express uncertainty about conditions outside its 8 categories. If you upload a photo of a condition it was not trained on (eczema, psoriasis, a rash from medication), it will still output a prediction with a score — it just will not know that it is wrong.

### Why all 8 scores matter

Looking at the full score table tells you more than just the top result. If the top score is 40% and the second-highest is 38%, the model is essentially tossing a coin between two conditions. If the top score is 91% and everything else is below 3%, the model is very confident.

---

## 7. The Grad-CAM Heatmap: Seeing What the AI Sees

### The problem with "black box" AI

An AI model that just says "this is acne" without any explanation is difficult to trust. You cannot verify whether it made the right call for the right reasons, or whether it noticed something irrelevant (like the background of the photo) by accident.

Grad-CAM solves this by creating a visual map of exactly which parts of the image influenced the decision most.

### What Grad-CAM stands for

**Gradient-weighted Class Activation Mapping**. Each word matters:

- **Gradient** — a gradient measures how much a small change in one place affects the final answer. If darkening a particular patch of pixels would dramatically change the confidence score, that patch has a high gradient — the model cares about it a lot.
- **Class Activation** — "activation" refers to how strongly a part of the model fires in response to a feature. "Class" means we are looking at activations specific to the predicted condition.
- **Mapping** — we turn these measurements into a map overlaid on the original photo.

### How to read the colours

The heatmap uses a temperature-style colour scale:

| Colour | Meaning |
|---|---|
| **Red / Orange** | Very high influence — the model focused here strongly |
| **Yellow** | Moderate influence |
| **Green** | Low influence |
| **Blue** | Near-zero influence — the model largely ignored this area |

### What good Grad-CAM output looks like

For a reliable prediction, you want the red and orange areas to be centred on the actual skin concern:
- For acne: the heated areas should be on the bumps and inflamed spots
- For dark spots: heating should be around the darker patches
- For pores: heating should be in the areas of visible pore texture

If the hottest areas are on the background, hair, or a non-skin region, that is a warning sign — the model may have made the right prediction for the wrong reason.

### Why the heatmap starts at 224×224 and gets resized

The model processes images at 224×224 pixels. The Grad-CAM is generated at that resolution, then scaled back up to your original photo's dimensions. This upscaling can make the heatmap look slightly soft or blurred — that is normal and expected, not a fault.

---

## 8. The 8 Skin Conditions

The model was trained to recognise these specific conditions. It can only choose from this list — it cannot detect anything outside it.

### Inflammatory Acne
Acne where the pores are infected and inflamed. Visually: red, raised bumps (papules), pus-filled spots (pustules), and sometimes cysts. The skin around the spots often looks red and irritated.

### Blackheads (Non-inflammatory Acne)
Pores clogged with a mixture of oil (sebum) and dead skin cells. Because the clog sits at the surface and is exposed to air, it oxidises and turns dark — hence "blackhead." There is no infection, so there is no redness or pain.

### Whiteheads (Non-inflammatory Acne)
Similar to blackheads, but the clogged pore is sealed at the surface. Because no air reaches the plug, it stays white or skin-coloured. Like blackheads, there is no inflammation.

### Skin Redness
Persistent redness that may cover larger areas of the face. This can be related to rosacea, sensitivity, broken capillaries, or environmental triggers. The model looks for diffuse redness patterns across the cheeks, nose, and forehead.

### Dark Spots (Hyperpigmentation)
Flat, darkened patches where the skin has produced excess melanin (the pigment that gives skin its colour). Common causes include sun exposure, post-acne marks, and hormonal changes. The model identifies areas of localised colour contrast that are darker than surrounding skin.

### Pigmentation
Similar to dark spots but often describing broader, more diffuse uneven colouring across larger skin areas — melasma and sun-induced unevenness being common examples.

### Enlarged Pores
Pores that are visibly stretched or open, typically concentrated around the nose and cheeks. The model identifies the repeating dotted texture pattern these create on the skin's surface.

### Fine Lines and Wrinkles
Lines and creases formed by repeated facial movements and loss of skin elasticity over time. The model detects the characteristic line patterns at the corners of eyes, forehead, and around the mouth.

---

## 9. How the Recommendations Work

The recommendations are not generated by AI — they come from a curated reference table (`skin_recommendations.csv`) built by reviewing dermatology literature and ingredient research for each of the 8 conditions.

### Structure of the recommendations

For each condition the table stores:

| Field | What it contains |
|---|---|
| **Explanation** | A plain description of what the condition is and what causes it |
| **Recommended ingredients** | Clinically studied ingredients known to help this condition |
| **Suggested products** | Specific Tvisha product formulations |
| **Skincare advice** | Daily routine steps and lifestyle tips |

### How the lookup works

The predicted condition name from the AI (e.g., `"inflammatory acne"`) is compared against the `predicted_class` column in the table. The matching row is retrieved and its contents are displayed on the results page.

This is deliberately simple — a direct lookup, not another AI prediction. This means the recommendations are consistent and auditable: you can read the table yourself and verify what will be shown for any given condition.

### Why ingredients matter

Ingredients are listed because they are the functional units of skincare — the actual substances that interact with your skin. Product formulations change; ingredients stay stable. Teaching you which ingredients to look for makes the advice useful even if specific products are discontinued or reformulated.

---

## 10. What the AI Cannot Do

Being honest about limitations is as important as explaining capabilities.

### It is not a medical diagnosis

The system classifies visual patterns in photographs. A dermatologist diagnosis involves physical examination, patient history, sometimes a skin scraping or biopsy, and clinical judgement built over years. The AI has none of these. It can surface a useful starting point; it cannot replace professional medical assessment.

### It only knows 8 conditions

There are hundreds of skin conditions. If you have something not in the model's list — psoriasis, eczema, a drug reaction, a fungal infection, skin cancer — the model will still pick the closest-looking item from its 8 options. It has no way to say "I don't know." This is one of the most important limitations to understand.

### Photo quality affects accuracy significantly

The model was trained on reasonably well-lit, reasonably focused photos of skin. If your photo is:
- Very dark or overexposed
- Blurry
- Taken at an unusual angle
- Heavily filtered or edited
- Showing mostly hair, background, or clothing

…the prediction will be unreliable. The closer the photo is to a well-lit, close-up, un-filtered image of the skin concern, the better the result.

### It cannot see beneath the skin

The model only analyses surface appearance. Many skin conditions have identical surface presentations but different underlying causes that require different treatments.

### Confidence numbers are relative, not absolute

As noted in Section 6, a 70% confidence score means the model is more certain about this condition than the other 7 — it does not mean the prediction is 70% likely to be correct in an absolute sense.

---

## 11. Glossary of Key Terms

| Term | Plain-English meaning |
|---|---|
| **AI / Artificial Intelligence** | A computer program that learns from examples rather than following hand-written rules |
| **Neural network** | A layered mathematical structure that transforms data progressively to extract patterns |
| **EfficientNet-B0** | The specific pre-trained neural network architecture used in Tvisha Skin |
| **Training** | The process of adjusting the model's internal settings by exposing it to labelled examples |
| **Dataset** | The collection of labelled photographs used to train the model |
| **Epoch** | One complete pass through the entire training dataset |
| **Loss** | A number measuring how wrong the model's predictions are — lower is better |
| **Overfitting** | When a model memorises training examples instead of learning general patterns |
| **Transfer learning** | Starting with a model already trained on a large general dataset, then fine-tuning it for a specific task |
| **Weights / Parameters** | The millions of internal numbers inside the model that encode everything it has learned |
| **Softmax** | The mathematical function that converts raw model scores into percentages that sum to 100% |
| **Confidence score** | The percentage the model assigned to its top prediction, relative to the other options |
| **Grad-CAM** | A technique that highlights which parts of an image most influenced the model's decision |
| **Gradient** | A measure of how sensitive the model's output is to a change in a particular input |
| **Heatmap** | A colour-coded overlay where hot colours (red/orange) indicate high importance |
| **Predicted class** | The condition name with the highest confidence score |
| **Ground truth** | The correct human-assigned label for a training photo |
| **Pre-processing** | Transforming the raw photo into the exact format the model expects |
| **Forward pass** | Sending an image through all model layers to produce a prediction |
| **Data URI** | A way to embed an image directly in a web page without saving it to a server |

---

*Document version: 1.0 — Tvisha Skin Analysis System*
