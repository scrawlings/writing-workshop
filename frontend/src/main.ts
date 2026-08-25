import "./style.css";
import { appTitle } from "./greeting";

const heading = document.createElement("h1");
heading.textContent = appTitle();

document.querySelector<HTMLDivElement>("#app")!.append(heading);
