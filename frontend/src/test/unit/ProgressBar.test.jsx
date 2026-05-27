import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import ProgressBar from "../../components/ProgressBar";

describe("ProgressBar (модульный)", () => {
  it("shows rounded percent value", () => {
    render(<ProgressBar value={42.6} />);
    expect(screen.getByText("43%")).toBeInTheDocument();
  });

  it("clamps values above 100", () => {
    render(<ProgressBar value={150} />);
    expect(screen.getByText("100%")).toBeInTheDocument();
  });

  it("clamps negative values to 0", () => {
    render(<ProgressBar value={-10} />);
    expect(screen.getByText("0%")).toBeInTheDocument();
  });
});
