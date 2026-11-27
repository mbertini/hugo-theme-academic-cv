---
title: Improving Zero-Shot Generalization of Learned Prompts via Unsupervised Knowledge
  Distillation
date: '2024-01-01T00:00:00Z'
publishDate: '2024-01-01T00:00:00Z'
publication_types:
- paper-conference
publication: Proc. of the European Conference on Computer Vision (ECCV)
publication_short: ''
summary: ''
featured: false
authors:
- Marco Mistretta
- Alberto Baldrati
- me
- Andrew D. Bagdanov
abstract: Vision-Language Models (VLMs) demonstrate remarkable zero-shot generalization
  to unseen tasks, but fall short of the performance of supervised methods in generalizing
  to downstream tasks with limited data. Prompt learning is emerging as a parameter-efficient
  method for adapting VLMs, but state-of-the-art approaches require annotated samples.
  In this paper we propose a novel approach to prompt learning based on unsupervised
  knowledge distillation from more powerful models. Our approach, which we call Knowledge
  Distillation Prompt Learning (KDPL), can be integrated into existing prompt learning
  techniques and eliminates the need for labeled examples during adaptation. Our experiments
  on more than ten standard benchmark datasets demonstrate that KDPL is very effective
  at improving generalization of learned prompts for zero-shot domain generalization,
  zero-shot cross-dataset generalization, and zero-shot base-to-novel class generalization
  problems. KDPL requires no ground-truth labels for adaptation, and moreover we show
  that even in the absence of any knowledge of training class names it can be used
  to effectively transfer knowledge.
tags:
- Computer Vision
- deep learning
- zero shot learning
hugoblox:
  ids:
    doi: 10.1007/978-3-031-72907-2_27
---
