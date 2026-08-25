import "./style.css";
import { appTitle } from "./greeting";
import { redirectIfUnauthenticated } from "./auth-guard";

await redirectIfUnauthenticated(window.location);

const heading = document.createElement("h1");
heading.textContent = appTitle();

document.querySelector<HTMLDivElement>("#app")!.append(heading);
