# OKF governance: a proposal for comment

Draft for comment, updated 8 December 2026. Nothing in this document is in force until the governance files are merged into the OKF repo. To comment, open an [issue](https://github.com/open-knowledge-format/open-knowledge-format/issues) or a [discussion](https://github.com/open-knowledge-format/open-knowledge-format/discussions) on the repo.

OKF (Open Knowledge Format) is an open format for knowledge: the metadata, context, and curated insight about data and systems. People and agents can read it ([SPEC.md](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md)). Google created OKF. Today its maintainers all work at Google, and Google holds the project's domain and the GitHub organization. This proposal moves control to the people and organizations who build on OKF.

The proposal uses MVG (Minimum Viable Governance), a set of ready-made governance files that GitHub publishes for open source projects ([MVG README](https://github.com/github/MVG/blob/main/README.md)). It follows MVG's rules as written at every stage. It needs no new foundation and charges no fees.

## Summary

- **Two levels.** A Steering Committee oversees the OKF organization on GitHub. Maintainers run each project day to day ([MVG README](https://github.com/github/MVG/blob/main/README.md)). OKF has one project today: the repo that holds the spec, the reference agent, the viewer, samples and bundles.
- **Rules.** MVG's, unchanged. Both levels work by consensus first. Votes are discussed in public. Maintainer decisions can be appealed. The charter changes only with a 3/4 vote.
- **Seats.** The first Steering Committee members sign when the files are merged. After that the committee adds members by a 3/4 vote ([charter 2.2](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#2-steering-committee)). Google would name one member.
- **Name.** The Steering Committee manages how the name is used. No trademark work is planned for it.
- **Domain and GitHub organization.** Google holds them today. The intent is that Google hands them over once members from at least two other organizations are on the committee, either to the participating organizations jointly or to a neutral foundation. This needs approval inside Google that is still being sought, so it is not yet a commitment.
- **License.** Apache 2.0, unchanged.
- **Dates.** Draft files in December 2026. Files merged and the committee seated by 31 January 2027. Handover and v1.0 by the end of 2027. Every date is a target.
- **What would help now.** Comments on the trade-offs and on the questions near the end of this document, and an early signal from any organization that would sign as a first member.

## How OKF would be governed

| Body | What it does | Who | How to join |
|---|---|---|---|
| Steering Committee | Oversees the whole OKF organization on GitHub. MVG gives it "all technical oversight, project approval and oversight, policy oversight, and trademark management" ([charter 2.1](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#2-steering-committee)). It also hears appeals ([project governance 2.2](https://github.com/github/MVG/blob/main/project-docs/GOVERNANCE.md#2-decisions)). | The voting members listed in STEERING-COMMITTEE.md. MVG sets no size and no limit per organization. The committee appoints a chair. | The first members sign when the files are merged ([MVG README](https://github.com/github/MVG/blob/main/README.md)). After that the committee adds members by a 3/4 vote ([charter 2.2](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#2-steering-committee)). |
| Maintainers | Run a project day to day: organize the work on it and judge when there is consensus ([project governance 1.1](https://github.com/github/MVG/blob/main/project-docs/GOVERNANCE.md#1-roles)). | The people listed in MAINTAINERS.md. Today they all work at Google. | The approval of the current maintainers ([project governance 1.1](https://github.com/github/MVG/blob/main/project-docs/GOVERNANCE.md#1-roles)). Proposed requirement: a record of contributions that were reviewed and merged. |
| Contributors | Open issues, propose changes, send pull requests. | Anyone. | Start contributing ([CONTRIBUTING.md](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/CONTRIBUTING.md)). |

The rules are MVG's own. This proposal adds none.

- **Consensus first.** Both levels try to agree. Full agreement is preferred but not required. If the Steering Committee cannot reach consensus, it votes: one vote per member, and a simple majority of all voting members decides ([charter 3](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#3-voting)).
- **Votes in the open.** The chair gives notice of a vote, and the discussion before it is open to the public ([charter 3.2](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#3-voting)). Nothing shared in the project is confidential ([charter 7](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#7-no-confidentiality)).
- **Appeals.** A maintainer decision can be appealed by opening an issue. The maintainers answer in writing. If they refuse, the appeal goes to the Steering Committee ([project governance 2.2](https://github.com/github/MVG/blob/main/project-docs/GOVERNANCE.md#2-decisions)).
- **Open and balanced.** Anyone affected can take part, with "no undue financial barriers to participation", and contributors from different interests are sought ([project governance 3](https://github.com/github/MVG/blob/main/project-docs/GOVERNANCE.md#3-how-we-work)).
- **Leaving the committee.** A member can resign, can be removed by a 3/4 vote, or can be removed by a vote after three months without response ([charter 2.2](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#2-steering-committee), [charter 4](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#4-termination-of-membership)).
- **Changing the rules.** The charter and the policies change only with a 3/4 vote of the committee ([charter 9](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#9-amendments)). A project's own governance changes with 2/3 of its maintainers and the committee's approval ([project governance 6](https://github.com/github/MVG/blob/main/project-docs/GOVERNANCE.md#6-amendments)).

## The first Steering Committee

MVG has the first committee members sign when the files are published ([MVG README](https://github.com/github/MVG/blob/main/README.md)). It does not say how many there are or which organizations they come from. OKF has one founding company, so the proposal is:

- Google names one voting member. MVG sets no limit per organization. With one vote, Google can be outvoted as soon as two other members have joined.
- Any organization that is ready when the files are merged signs as a first member alongside Google.
- After that, the committee adds members by MVG's 3/4 vote. MVG has no test for a seat.
- The same rules apply before and after other members join. There are no interim rules.

Until a member from another organization joins, the committee is Google's member alone. That is the main trade-off of using MVG as written. It is set out under "Trade-offs".

Signing is a commitment. A member who signs for an organization states that they have authority to bind that organization to the charter and the policies ([STEERING-COMMITTEE.md](https://github.com/github/MVG/blob/main/org-docs/STEERING-COMMITTEE.md)).

## Name, domain and GitHub organization

MVG says a project's names and marks are "controlled by the Organization" ([charter 5](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#5-trademarks)) and makes the Steering Committee responsible for managing them ([charter 2.1](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#2-steering-committee)). It has no rule for who holds a project's domain or GitHub organization, and it expects a "corporate home" only once the group holds money ([MVG README](https://github.com/github/MVG/blob/main/README.md)). For OKF, the committee manages the name from the start, and the domain and the GitHub organization move in two stages.

- **Name.** The Steering Committee decides how the name may be used, starting from MVG's [trademark policy](https://github.com/github/MVG/blob/main/org-docs/TRADEMARKS.md), which sets the same rules for everyone. No trademark work is planned for the name.
- **Stage 1.** Google holds the domain and the GitHub organization.
- **Stage 2.** Once voting members from at least two organizations other than Google are on the committee, the committee chooses where the two go, and Google hands them over. The target is the end of 2027.

The committee would choose between two routes:

- **Shared custody.** Admins from several committee organizations on the GitHub organization, and an organization other than Google holding the domain. Whether Google can hand over on this route without a foundation is still being checked.
- **A neutral foundation.** One body holds both. This proposal does not pick a foundation. See "Moving to a foundation later".

Status: the handover needs approval inside Google, and that approval is still being sought. Until it is given, the handover is intent and not a commitment. This document will be updated when that changes. MVG has no rule for when a founder hands over, so the trigger in Stage 2 would be part of Google's commitment.

While Google holds the GitHub organization, two things follow:

- The organization's admins are Google employees. Maintainers from other organizations get GitHub's maintain role, which lets them merge changes.
- Contributors sign Google's Contributor License Agreement ([CONTRIBUTING.md](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/CONTRIBUTING.md)).

## License, contributor terms and policies

- **License.** Apache 2.0, unchanged ([LICENSE.md](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/LICENSE.md)). MVG asks projects to use a specification agreement for specifications "unless otherwise approved" ([charter 8](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#8-project-criteria)). The Steering Committee would approve Apache 2.0 under that clause.
- **Contributor terms.** MVG's rule is that contributions are accepted under the project's license, with no separate agreement ([contributing file](https://github.com/github/MVG/blob/main/project-docs/CONTRIBUTING.md)). While Google holds the GitHub organization, contributors also sign Google's Contributor License Agreement, as [CONTRIBUTING.md](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/CONTRIBUTING.md) requires today. After a handover, MVG's rule applies unless the new holder sets its own terms.
- **Antitrust.** The committee brings competitors together. MVG includes a short [antitrust policy](https://github.com/github/MVG/blob/main/org-docs/ANTITRUST.md) and binds the committee to it ([charter 6](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#6-antitrust-policy)).
- **Code of conduct.** [Already in the repo](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/CODE_OF_CONDUCT.md). It names a Google address as the contact for reports. That contact would change at handover.
- **Money.** The project holds none and charges no fees, so it needs no legal entity.

## Files that would be added to the repo

MVG ships nine template files in two folders ([MVG repo](https://github.com/github/MVG)). Six would be new for OKF. Three exist already.

Organization files:

- CHARTER.md: the mission, the Steering Committee, voting, trademarks, the criteria for projects, and how the charter changes. OKF writes in its mission and its license. The rest stays as MVG wrote it.
- STEERING-COMMITTEE.md: the members. Each one signs by adding their name and organization.
- TRADEMARKS.md and ANTITRUST.md: MVG's texts.
- CODE\_OF\_CONDUCT.md: already in the repo.

Project files:

- GOVERNANCE.md: roles, consensus, appeals, and how the project's rules change.
- MAINTAINERS.md: the maintainers and their organizations. Each one signs.
- CONTRIBUTING.md: already in the repo. It gains the requirements for becoming a maintainer.
- LICENSE.md: already in the repo.

MVG puts the organization files in a repository of their own ([MVG README](https://github.com/github/MVG/blob/main/README.md)). OKF has one repo today, so they can start in a governance folder of that repo and move when a second project is added.

## What this proposal fills in

MVG leaves four things for each project to fill in:

| Topic | MVG as written | Proposal |
|---|---|---|
| Mission | The charter has a blank for it ([MVG README](https://github.com/github/MVG/blob/main/README.md)). | Drafted by the maintainers and shared with the draft files. |
| First members | The first members sign when the files are published ([MVG README](https://github.com/github/MVG/blob/main/README.md)). | One member named by Google, plus any organization ready to sign by 31 January 2027. |
| Becoming a maintainer | Each project writes down its own requirements ([contributing file](https://github.com/github/MVG/blob/main/project-docs/CONTRIBUTING.md)). The current maintainers approve new ones ([project governance 1.1](https://github.com/github/MVG/blob/main/project-docs/GOVERNANCE.md#1-roles)). | A record of contributions that were reviewed and merged. |
| License | The project chooses one ([MVG README](https://github.com/github/MVG/blob/main/README.md)). For a specification, a specification agreement unless otherwise approved ([charter 8](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#8-project-criteria)). | Apache 2.0 for the spec and the code, approved under that clause. |

Three things apply on top of MVG for as long as Google holds the GitHub organization. Google holds the domain and the organization. Contributors sign Google's Contributor License Agreement. The organization's admins are Google employees. All three end at handover.

## Timeline

Every date is a target and may move. The handover dates also depend on the approval inside Google.

| Target | Milestone | Done when |
|---|---|---|
| 18 Dec 2026 | Draft files for comment | MVG's files, filled in for OKF, are shared for comment. |
| 31 Jan 2027 | Files merged; Steering Committee seated | The charter, the policies and the project governance are in the repo. The first committee members have signed STEERING-COMMITTEE.md, and the maintainers have signed MAINTAINERS.md. A roadmap to v1.0 is public. |
| 28 Feb | First maintainer from outside Google | Holds GitHub's maintain role and has signed MAINTAINERS.md. |
| 31 Mar | Two maintainers from outside Google | The first spec release under these rules is out. |
| 15 Apr | Other organizations on the Steering Committee | Voting members from at least two organizations other than Google have been voted in and have signed STEERING-COMMITTEE.md. |
| 30 Jun | Handover route chosen | The committee has chosen between shared custody and a foundation. |
| 30 Sep | v1.0 release candidate | Conformance tests cover every mandatory rule in the spec (every MUST). |
| Q4 2027 | Handover complete; v1.0 released | Google is no longer the only holder of the domain and GitHub organization. Two tools that produce OKF and two that consume it, from different organizations, pass the conformance tests. |
| 30 Jun 2028 | Foundation review | Only if the committee chose shared custody: it has decided whether to move OKF to a neutral foundation. |

## How to take part

- **Now: comment.** Open an issue or a discussion on the OKF repo. The most useful comments say what would stop an organization from taking part.
- **December 2026: read the draft files.** They are MVG's files with OKF's mission, license and maintainer requirements filled in. An organization that plans to sign may want its own lawyers to read the charter, the trademark policy and the antitrust policy.
- **By 31 January 2027: sign as a first member.** An organization that wants to be a first Steering Committee member says so before the files are merged, and its member signs STEERING-COMMITTEE.md.
- **From February 2027: contribute and maintain.** Contributors whose changes are reviewed and merged can be approved as maintainers by the current ones.
- **From April 2027: join the Steering Committee.** The committee adds members by a 3/4 vote.
- **Mid 2027: choose the handover route.** The committee members choose between shared custody and a foundation.

## Trade-offs

MVG is light. These are its costs for OKF.

- **The Steering Committee starts as Google's.** Unless another organization signs at the start, the only member is Google's, and that member decides who joins next. MVG has no test for a seat. What another organization can rely on is limited: Google's stated intent, and MVG's rule that the discussion before a vote is public ([charter 3.2](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#3-voting)).
- **No limit on seats per organization, and no rule about buying influence.** MVG relies on the committee's votes and on a general principle of balance ([project governance 3](https://github.com/github/MVG/blob/main/project-docs/GOVERNANCE.md#3-how-we-work)). It says there are to be no undue financial barriers to participation, and nothing more about money.
- **Company seats and technical control sit in one body.** MVG's committee has all technical oversight ([charter 2.1](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#2-steering-committee)). MVG does not separate the two.
- **Google holds the domain and the GitHub organization until handover, and the handover is not yet approved.** Until then Google also holds the admin rights.
- **Contributors sign an agreement with Google until handover.**
- **MVG is a beta template written mainly for software.** Its files are marked MVG-0.1-beta and were last changed in March 2024 ([commit history](https://github.com/github/MVG/commits/main)). It describes itself as governance for "free and open source projects" ([MVG README](https://github.com/github/MVG/blob/main/README.md)) and points specifications to a separate agreement ([charter 8](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#8-project-criteria)).
- **Dates may slip.** If no organization from outside Google has joined the committee by 15 April 2027, OKF stays Google-led under MVG's rules. The handover waits too, because there is nobody to hand over to.

## Questions for comment

Comments on these would change the proposal most.

1. Would your organization sign as a first Steering Committee member? If not, what would need to change?
2. Is the handover trigger right: voting members from two organizations other than Google?
3. Shared custody or a neutral foundation: which would your organization prefer? Would it be willing to be one of the holders?
4. Is Apache 2.0 enough for the spec, or would your organization need patent terms written for specifications, such as the agreements MVG points to ([charter 8](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#8-project-criteria))?
5. MVG lets the committee change the charter by a 3/4 vote. Is there a rule your organization would want in place before it joins, such as a limit on seats per organization?
6. Is the proposed requirement for becoming a maintainer clear enough to plan against?

## Moving to a foundation later

MVG expects this step. Its README says that when a group needs a "corporate home", typically when it begins holding money, MVG is designed to make that transition easy ([MVG README](https://github.com/github/MVG/blob/main/README.md)). In this proposal a foundation is one of the two routes the Steering Committee can choose for the domain and GitHub organization. If the committee chooses shared custody first, a foundation stays open as a later step.

A move would need three things:

- A 3/4 vote of the committee, because a move replaces the charter ([charter 9](https://github.com/github/MVG/blob/main/org-docs/CHARTER.md#9-amendments)).
- The agreement of whoever holds the domain and GitHub organization at the time.
- The foundation's acceptance.

Signs that it is time to move:

- The project starts to hold money or needs shared staff. This is MVG's own trigger.
- An organization says it cannot take part unless a neutral body hosts the project.
- More than about ten organizations sit on the committee.
- A dispute about the name or about admin rights that the holders cannot settle.
- An adopter, such as a regulated company or a public body, needs a formal standards route.

## Where OKF is today

As of 3 December 2026.

| Area | Today |
|---|---|
| Spec | Version 0.3 ([SPEC.md](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md)). |
| Repository | One public repo, [open-knowledge-format/open-knowledge-format](https://github.com/open-knowledge-format/open-knowledge-format), in a GitHub organization that Google manages. A second copy exists under [GoogleCloudPlatform](https://github.com/GoogleCloudPlatform/open-knowledge-format). It would be archived with a pointer to the first. |
| License | Apache 2.0 ([LICENSE.md](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/LICENSE.md)). |
| Contributor terms | Google's Contributor License Agreement ([CONTRIBUTING.md](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/CONTRIBUTING.md)). |
| Governance files | A code of conduct ([CODE\_OF\_CONDUCT.md](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/CODE_OF_CONDUCT.md)). No charter, governance file or maintainers file yet. |
| Who decides | Maintainers who all work at Google. Changes are reviewed through pull requests ([CONTRIBUTING.md](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/CONTRIBUTING.md)). There is no written rule for who decides. |
| Name, domain and GitHub organization | Google holds the domain and the GitHub organization. No trademark work is planned for the name. |

## Sources

- MVG is published by GitHub under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Every MVG rule in this document links to the file and section it comes from in the [MVG repo](https://github.com/github/MVG).
- Facts about OKF are from the [OKF repo](https://github.com/open-knowledge-format/open-knowledge-format) as of 3 December 2026.
- Not MVG's text, and open to comment: the four proposals in "What this proposal fills in", the handover and its trigger, and every date.
