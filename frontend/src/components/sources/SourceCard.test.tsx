import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { SourceCard } from "./SourceCard";

describe("SourceCard", () => {
  it("renders document source metadata", () => {
    render(<SourceCard source={{ document_name: "Employee Handbook.pdf", page: 12, section: "Annual Leave" }} />);

    expect(screen.getByText("Employee Handbook.pdf")).toBeInTheDocument();
    expect(screen.getByText(/Page 12/)).toBeInTheDocument();
    expect(screen.getByText(/Annual Leave/)).toBeInTheDocument();
  });
});

