---
title: Preserving Low-Quality Video through Deep Learning
date: '2020-01-01T00:00:00Z'
publishDate: '2020-01-01T00:00:00Z'
publication_types:
- paper-conference
publication: '{IOP} Conference Series: Materials Science and Engineering - International
  Conference Florence Heri-tech: the Future of Heritage Science and Technologies'
publication_short: ''
summary: ''
featured: false
authors:
- Leonardo Galteri
- Lorenzo Seidenari
- Tiberio Uricchio
- me
- Alberto Del Bimbo
abstract: Lossy video stream compression is performed to reduce the bandwidth and
  storage requirements. Moreover also image compression is a need that arises in many
  circumstances.It is often the case that older archive are stored at low resolution
  and with a compression rate suitable for the technology available at the time the
  video was created. Unfortunately, lossy compression algorithms cause artifact. Such
  artifacts, usually damage higher frequency details also adding noise or novel image
  patterns. There are several issues with this phenomenon. Low-quality images can
  be less pleasant to persons. Object detectors algorithms may have their performance
  reduced. As a result, given a perturbed version of it, we aim at removing such artifacts
  to recover the original image. To obtain that, one should reverse the compression
  process through a complicated non-linear image transformation. We propose a deep
  neural network able to improve image quality. We show that this model can be optimized
  either traditionally, directly optimizing an image similarity loss (SSIM), or using
  a generative adversarial approach (GAN). Our restored images have more photorealistic
  details with respect to traditional image enhancement networks. Our training procedure
  based on sub-patches is novel. Moreover, we propose novel testing protocol to evaluate
  restored images quantitatively. Differently from previously proposed approaches
  we are able to remove artifacts generated at any quality by inferring the image
  quality directly from data. Human evaluation and quantitative experiments in object
  detection show that our GAN generates images with finer consistent details and these
  details make a difference both for machines and humans.
hugoblox:
  ids:
    doi: 10.1088/1757-899x/949/1/012068
links:
- type: source
  url: https://doi.org/10.1088%2F1757-899x%2F949%2F1%2F012068
---
