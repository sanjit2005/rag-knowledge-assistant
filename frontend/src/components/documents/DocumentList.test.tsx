import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { DocumentList } from "./DocumentList";

describe("DocumentList", () => {
  it("renders an empty state", () => {
    render(<DocumentList documents={[]} onDelete={vi.fn()} />);

    expect(screen.getByText(/No documents uploaded yet/)).toBeInTheDocument();
  });
});

