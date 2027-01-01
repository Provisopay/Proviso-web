import { expect, it } from "vitest";
import { queryKey } from "./index";

it("separates data by account", () => {
  expect(queryKey("testnet", "C1", "GA", "po")).not.toEqual(queryKey("testnet", "C1", "GB", "po"));
});
