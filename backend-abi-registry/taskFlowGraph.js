class TaskFlowGraph {
  constructor(options = {}) {
    this.nodes = new Map();
    this.edges = [];
  }

  register(graph) {
    if (!graph) return { success: false, error: 'Graph cannot be null or undefined' };
    if (graph.nodes) {
      for (const node of graph.nodes) {
        this.nodes.set(node.id || node.name, node);
      }
    }
    if (graph.edges) {
      this.edges.push(...graph.edges);
    }
    return { success: true, nodeCount: this.nodes.size, edgeCount: this.edges.length };
  }

  toRegisterParams(graph) {
    const target = graph || { nodes: Array.from(this.nodes.values()), edges: this.edges };
    return {
      nodes: target.nodes || [],
      edges: target.edges || [],
      timestamp: Date.now(),
    };
  }
}

module.exports = { TaskFlowGraph };
