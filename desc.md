Fig. 7 shows an input graph with twelve vertices and five separating triangles: (𝑎𝑏𝑔), (𝑐𝑔𝑑), (𝑑𝑔𝑘), (𝑑𝑔𝑓) and (𝑑𝑓 𝑒). We will use this input graph as a worked-out example to demonstrate the proposed work. 
Algorithm 1 transforms an input graph 𝐺(𝑉 , 𝐸) into 𝐺alt(𝑉′, 𝐸′), where the edges of 𝐺 are represented by nodes and separating triangles of 𝐺 by edges (see Figs. 7 and 8). Here, we transform the problem of finding the set S into a vertex cover problem, i.e., identify a set of vertices in graph 𝐺alt such that each edge in 𝐺alt is incident to at least one of these vertices. With this, we guarantee that each separating triangle is represented by at least one candidate in the eventual S, that candidate being the edge corresponding to the vertex that will cover the separating triangle in 𝐺alt. Using this guarantee, we are able to proceed to apply the procedure described previously to eliminate all separating triangles.
For the input graph in Fig. 7, Line 2 of the Algorithm 1 identifies the five separating triangles: (𝑎𝑏𝑔), (𝑐𝑔𝑑), (𝑑𝑔𝑘), (𝑑𝑔𝑓) and (𝑑𝑓 𝑒). Lines 4–8 add those edges of 𝐺 to set 𝑉' which are part of more than one separating triangles. For 𝐺 in Fig. 7, lines 4–8 add edges (𝑔, 𝑑) and (𝑑, 𝑓) to set 𝑉′. Lines 9–17 iterate through all separating triangles, ensuring that at least two edges of each separating triangle are in set 𝑉′. After execution of lines 9–17, edges (𝑏, 𝑔), (𝑎, 𝑔), (𝑔, 𝑐), (𝑔, 𝑘) and (𝑒, 𝑑) will be added to set 𝑉′. Lines 18–25 populate the edge set of the new graph, by considering the edges in 𝑉′ which are a part of same separating triangles. For Fig. 7, the set 𝐸′ will contain edges ((𝑎, 𝑔), (𝑏, 𝑔)), ((𝑔, 𝑐), (𝑔, 𝑑)), ((𝑔, 𝑑), (𝑔, 𝑘)), ((𝑔, 𝑑), (𝑑, 𝑓)), ((𝑑, 𝑓), (𝑒, 𝑑)). Fig. 8 shows the graph 𝐺alt obtained for 𝐺 in Fig. 7. Each separating triangle from 𝐺 is represented by at least one edge in 𝐺alt.
Now, we need to identify a vertex cover for the new graph 𝐺alt. The minimum vertex cover problem is NP-complete, hence we cannot generate an efficient algorithm to find a minimum vertex cover. Here, we use a polynomial time approximation algorithm to find the vertex cover. Algorithm 2 takes a graph 𝐺 as input and returns a set 𝑉cover representing the vertex cover of the graph 𝐺. The set 𝑉cover is not the minimum vertex cover but it will be at most twice as big as the minimum cover. Fig. 9 shows the implementation of Algorithm 2 on Fig. 8.

Algorithm 1: Vertex-cover Problem Transformation
1 function ALTGRAPHGENERATION (𝐺(𝑉 , 𝐸))
2 𝑠𝑒𝑝_𝑡𝑟𝑖 ← 𝑠𝑒𝑝𝑇 𝑟𝑖(𝐺) // 𝑠𝑒𝑝𝑇 𝑟𝑖(𝐺) = separating triangles for
graph 𝐺
3 𝑉
′ ← {}
4 for 𝑒𝑑𝑔𝑒 in 𝐸 do
// 𝑐𝑜𝑢𝑛𝑡(𝑎, 𝑏) = number of elements of b having a
5 if 𝑐𝑜𝑢𝑛𝑡(𝑒𝑑𝑔𝑒, 𝑠𝑒𝑝_𝑡𝑟𝑖) > 1 then
6 𝑉
′ ← 𝑉
′ + {𝑒𝑑𝑔𝑒}
7 end
8 end
9 for tri in sep_tri do
10 while |𝑡𝑟𝑖 ∩ 𝑉
′
| < 2 do
11 for 𝑒𝑑𝑔𝑒 in 𝑡𝑟𝑖 do
12 if 𝑒𝑑𝑔𝑒 not in 𝑉
′
then
13 𝑉
′ ← 𝑉
′ + {𝑒𝑑𝑔𝑒}
14 end
15 end
16 end
17 end
18 𝐸′ ← {} // 𝑐𝑜𝑛𝑡𝑎𝑖𝑛𝑠(𝑠𝑒𝑝_𝑡𝑟𝑖, 𝑢, 𝑣) = True if ∃𝑠 ∈ 𝑠𝑒𝑝_𝑡𝑟𝑖 ∣ 𝑢 ∈ 𝑠, 𝑣 ∈ 𝑠
19 for 𝑢 in 𝑉
′ do
20 for 𝑣 in 𝑉
′ do
21 if 𝑢 ≠ 𝑣 and 𝑐𝑜𝑛𝑡𝑎𝑖𝑛𝑠(𝑠𝑒𝑝_𝑡𝑟𝑖, 𝑢, 𝑣) then
22 𝐸′ ← 𝐸′ + {(𝑢, 𝑣)}
23 end
24 end
25 end
26 return 𝐺alt(𝑉
′
, 𝐸′
)

Following Algorithm 2, first, a random edge ((𝑎, 𝑔), (𝑏, 𝑔)) is selected as per line 4. It is added to the cover 𝑉cover being built (line 5). A compilation of all edges on (𝑎, 𝑔) and (𝑏, 𝑔) is generated in lines 6 and 7, consisting in this case of only ((𝑎, 𝑔), (𝑏, 𝑔)) itself. With lines 8 and 9, such edges are deleted. This process is repeated until all edges are removed from the graph. In the next iteration, random selection chooses ((𝑔, 𝑑), (𝑑, 𝑓)). Following lines 6 and 7 now collects all edges on (𝑔, 𝑑) and (𝑑, 𝑓). This consists of ((𝑔, 𝑑), (𝑑, 𝑓)), ((𝑔, 𝑑), (𝑔, 𝑐)), ((𝑔, 𝑑), (𝑔, 𝑘)) and ((𝑒, 𝑑), (𝑑, 𝑓)). All of these are subsequently eliminated, with ((𝑔, 𝑑), (𝑑, 𝑓)) added to 𝑉cover. With no edges remaining, Algorithm 2 now returns the cover.

Algorithm 2: Vertex-cover Approximation
1 functionVERTEXCOVERALG(𝐺(𝑉 , 𝐸))
2 𝑉cover ← {}
3 while |𝐸| > 0 do
4 (𝑢, 𝑣) ← 𝑟𝑎𝑛𝑑𝑜𝑚𝐸𝑑𝑔𝑒(𝐸) // 𝑟𝑎𝑛𝑑𝑜𝑚𝐸𝑑𝑔𝑒(𝐸) = random edge
from edge set 𝐸
5 𝑉cover ← 𝑉cover + {𝑢, 𝑣}
6 𝑒𝑑𝑔𝑒𝑠𝑢 ← 𝑖𝑛𝑐𝑖𝑑𝑒𝑛𝑡𝐸𝑑𝑔𝑒𝑠(𝑢) // 𝑖𝑛𝑐𝑖𝑑𝑒𝑛𝑡𝐸𝑑𝑔𝑒𝑠(𝑥) = edges
incident on vertex x
7 𝑒𝑑𝑔𝑒𝑠𝑣 ← 𝑖𝑛𝑐𝑖𝑑𝑒𝑛𝑡𝐸𝑑𝑔𝑒𝑠(𝑣)
8 for 𝑒𝑑𝑔𝑒 in 𝑢𝑛𝑖𝑜𝑛(𝑒𝑑𝑔𝑒𝑠𝑢
, 𝑒𝑑𝑔𝑒𝑠𝑣
) do
// 𝑢𝑛𝑖𝑜𝑛(𝑥) = union of two lists
9 𝐸 ← 𝐸 − {𝑒𝑑𝑔𝑒}
10 end
11 end
12 return 𝑉cover

The set 𝑉cover denotes the edges which must be sub-divided to remove all separating triangles from the given graph. Algorithm 3 takes a graph 𝐺 and an edge set 𝐸′ as input and breaks all edges from the graph to return a graph without separating triangles. Fig. 10 shows the implementation of Algorithm 3 on input graph from Fig. 7 and edge set in Fig. 9. 
The graph obtained from Algorithm 3 is a graph without separating triangles. We can obtain a rectangular floorplan for this graph using linear time algorithm proposed by Kant and He [30]. The rooms for extra vertices can then be merged to obtain a floorplan for the given graph. Fig. 11 shows the merging of rooms to obtain an orthogonal floorplan for Fig. 7.

Algorithm 3: Separating Triangle Removal
1 function SEPTRIREMOVAL 𝐺((𝑉 , 𝐸), 𝐸′
)
2 for 𝑒𝑑𝑔𝑒 in 𝐸′ do
3 (𝑢, 𝑣) ← 𝑒𝑑𝑔𝑒
4 𝐸 ← 𝐸 − 𝑒𝑑𝑔𝑒
5 𝑉 ← 𝑉 + 𝑣𝑛𝑒𝑤
6 𝐸 ← 𝐸 + (𝑢, 𝑣𝑛𝑒𝑤)
7 𝐸 ← 𝐸 + (𝑣𝑛𝑒𝑤, 𝑣)
8 end
// 𝑡𝑟𝑖𝑎𝑛𝑔𝑢𝑙𝑎𝑡𝑒(𝐺) = triangulated graph of 𝐺
9 𝐺 ← 𝑡𝑟𝑖𝑎𝑛𝑔𝑢𝑙𝑎𝑡𝑒(𝐺)
10 return 𝐺(𝑉 , 𝐸)