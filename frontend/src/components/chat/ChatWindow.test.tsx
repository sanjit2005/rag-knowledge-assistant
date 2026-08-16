import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ChatWindow } from "./ChatWindow";

describe("ChatWindow", () => {
  it("renders assistant messages and sources", () => {
    render(
      <ChatWindow
        loading={false}
        onSend={vi.fn()}
        messages={[
          {
            id: "1",
            role: "assistant",
            content: "Employees receive 20 days.",
            created_at: new Date().toISOString(),
            sources: [{ document_name: "Handbook.pdf", page: 12, section: "Leave" }]
          }
        ]}
      />
    );

    expect(screen.getByText("Employees receive 20 days.")).toBeInTheDocument();
    expect(screen.getByText("Handbook.pdf")).toBeInTheDocument();
  });
});

