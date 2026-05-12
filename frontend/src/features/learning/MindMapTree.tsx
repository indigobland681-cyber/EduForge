import type { MindMapNode } from "../../types";

interface MindMapTreeProps {
  node: MindMapNode;
}

export function MindMapTree({ node }: MindMapTreeProps) {
  return (
    <div className="mindmap-node">
      <div className="mindmap-box">
        <strong>{node.title}</strong>
        <span>{node.summary}</span>
      </div>
      {node.children.length ? (
        <div className="mindmap-children">
          {node.children.map((child) => (
            <MindMapTree key={child.title} node={child} />
          ))}
        </div>
      ) : null}
    </div>
  );
}
