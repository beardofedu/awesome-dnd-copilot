# Attribution and third-party content

This repository is an unofficial, community-created collection of original
instructions, prompts, examples, templates, and tools for tabletop roleplaying
campaigns. It is not affiliated with, endorsed by, or sponsored by GitHub,
Wizards of the Coast, or any other publisher.

“Dungeons & Dragons” and related names and marks belong to their respective
owners. They are used here only to describe the intended game and subject
matter. This repository does not grant permission to use those marks or imply
that any publisher has reviewed or endorsed these materials.

The [MIT License](./LICENSE) applies only to original material in this
repository that its contributors are entitled to license. It does not grant
rights to third-party names, trademarks, artwork, rules text, or other
third-party material. Do not copy published rules text, art, maps, or other
protected material into contributions or examples unless you have permission
or a license that allows it. When referencing external material, link to its
authorized source and identify any applicable license or attribution
requirements.

The selective installer includes the root `LICENSE` in every workspace. When
copying or distributing original material manually, include that license file
or retain its copyright and permission notices in a clear accompanying notice.
Check and preserve any separate attribution or license requirements for
third-party material.

Examples and sample campaign details are fictional. Contributors should not
include real campaign secrets, personal information, credentials, or private
content from players.

## System Reference Document content

The `srd-lookup` skill fetches rules text at run time from the
[Open5e API](https://open5e.com/). It bundles no rules text. It requests only
the System Reference Document 5.1 (`srd-2014`) and System Reference Document
5.2 (`srd-2024`), both published by Wizards of the Coast LLC under the
[Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/legalcode).
Output that quotes SRD text must keep the statement for its edition:

> **SRD 5.1 (2014):** This work includes material taken from the System
> Reference Document 5.1 ("SRD 5.1") by Wizards of the Coast LLC and available
> at https://dnd.wizards.com/resources/systems-reference-document. The SRD 5.1
> is licensed under the Creative Commons Attribution 4.0 International License
> available at https://creativecommons.org/licenses/by/4.0/legalcode.

> **SRD 5.2 (2024):** This work includes material from the System Reference
> Document 5.2 ("SRD 5.2") by Wizards of the Coast LLC, available at
> https://www.dndbeyond.com/srd. The SRD 5.2 is licensed under the Creative
> Commons Attribution 4.0 International License, available at
> https://creativecommons.org/licenses/by/4.0/legalcode.

The script adds the matching statement to every result.

The `encounter-budget` and `treasure-generator` skills bundle no published
tables. Supply your own.

## Third-party software

The resource catalog site vendors a trimmed build of
[Primer CSS](https://github.com/primer/css) and
[Primer Primitives](https://github.com/primer/primitives), © GitHub Inc.,
used under the MIT License. See
[`catalog/vendor/PRIMER-LICENSE.txt`](./catalog/vendor/PRIMER-LICENSE.txt).
