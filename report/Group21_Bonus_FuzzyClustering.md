# Bonus 1: Fuzzy c-means, the membership degrees of the six segments

*Code: `notebooks/Group21_Bonus_FuzzyClustering.ipynb`, run after the main notebook.*

## Motivation and method

Each member belongs to one final segment, but not every border is sharp: Guest hosts have the lowest silhouette (0.088). Fuzzy c-means (FCM; Bezdek, 1981), the soft counterpart of K-means, gives each member a degree of membership in every segment. It shows how firm each segment is, which ones overlap and how sure each action can be of its audience.

We wrote FCM's alternating steps in NumPy (scikit-learn, our library, has none), with fuzzifier *m* = 2, in the main notebook's merge space, on the 12,227 members with recorded revenue. Holding the centres at the segments' means, we classed each member as *majority* (own segment ≥ 0.5), *plurality* (own highest, below 0.5) or *closer to another segment*.

## Results

**Hard vs soft.** No number of clusters stands out: the normalised partition coefficient (Davé, 1996) prefers c = 2, the Xie–Beni index (Xie & Beni, 1991) c = 5. With six clusters, the best soft solution found keeps four segments (88–99% of their members), splits Core desk users by tenure and spend, and leaves Guest hosts without a centre. It agrees less with the final segments than K-means does (ARI 0.684 against 0.827).

![Figure B1. Membership of each final segment's members in their own segment (m = 2).](figures/bonus_fuzzy_membership_levels.png)

**Membership degrees (Figure B1).** 68.8% of the members hold a majority in their segment, from 96% of Dormant long-standing to 23% of Guest hosts. The share depends on *m* (88.8% at 1.5, 39.9% at 2.5), but the order of the segments hardly changes.

![Figure B2. Contested members (own segment below 0.5) by their closest other segment.](figures/bonus_fuzzy_contested_members.png)

**Overlap (Figure B2).** 31.2% of the members are contested, mostly between Core desk users and Short-stay light users (1,313) or Established high spenders (1,042). The 335 high spenders leaning to Dormant long-standing are mostly private offices (307): they visit rarely but, as the main notebook found, do not stay away.

**Uncertainty in the actions.** Open members eligible per action, the share with a majority and the soft audience (summed memberships: closeness to the profile, not buyers).

| Action (segment) | Eligible | Majority | Soft audience |
|---|---:|---:|---:|
| Billing check (Dormant long-standing) | 1,364 | 96.8% | 1,053 |
| Onboarding (Short-stay light users) | 594 | 82.8% | 404 |
| Flex offer (Core desk users) | 136 | 55.1% | 65 |
| Renewal priority (Established high spenders) | 486 | 43.0% | 240 |
| Event package (Event organisers) | 119 | 36.1% | 53 |
| Hosting bundle (Guest hosts) | 218 | 5.0% | 74 |

Three changes follow for the Strategic Recommendations:

1. **Record each member's level** and read every test by level against a control group.
2. **Track the renewals of the 162 open high spenders who visit rarely** (155 private offices) to learn whether rare use predicts leaving.
3. **Pilot the hosting bundle by behavior:** only 11 of its 218 eligible members hold a majority. Test it, against a control, on the 232 open members with guest passes on record who need no billing check or onboarding first (112 Guest hosts, 120 others).

## Challenges

A review found that our first runs stopped silently at 300 iterations, distorting the Xie–Beni index at c = 5; runs now stop with an error unless they converge within 2,000. The code reproduces the main notebook's R² and K-means agreement. A fixed cut-off such as 0.7 changes meaning with *m*, hence majority and plurality levels at three values of *m*.

*References, for the report's list: Bezdek, J. C. (1981). Pattern Recognition with Fuzzy Objective Function Algorithms. Plenum Press. Davé, R. N. (1996). Validating fuzzy partitions obtained through c-shells clustering. Pattern Recognition Letters, 17(6), 613–623. Xie, X. L., & Beni, G. (1991). A validity measure for fuzzy clustering. IEEE Transactions on Pattern Analysis and Machine Intelligence, 13(8), 841–847.*
