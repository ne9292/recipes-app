import { bootstrapApplication } from '@angular/platform-browser';
import { appConfig } from './app/app.config';
import { App } from './app/app'; // ודא שזה AppComponent ולא App

bootstrapApplication(App, appConfig)
  .catch((err) => console.error(err));