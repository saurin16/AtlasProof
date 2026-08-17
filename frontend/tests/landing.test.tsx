import React from "react";import {render,screen} from "@testing-library/react";import {vi,test,expect} from "vitest";import Landing from "@/app/page";
vi.mock("next/navigation",()=>({useRouter:()=>({push:vi.fn()})}));
test("landing communicates product and safety boundary",()=>{render(<Landing/>);expect(screen.getByRole("heading",{level:1})).toHaveTextContent("Your achievements deserve");expect(screen.getByText(/does not provide legal advice/)).toBeInTheDocument();expect(screen.getByRole("button",{name:/Try Demo Case/})).toBeInTheDocument()});
