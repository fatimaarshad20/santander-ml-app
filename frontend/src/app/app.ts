import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { FEATURES, Feature } from './feature-schema';
import { PredictionService, PredictionResponse } from './prediction.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './app.html',
  styleUrl: './app.css',
})
export class App {
  readonly fields = FEATURES;
  // Only the GitHub Pages copy has no backend; Docker/EC2 deployments proxy /api to the PHP API.
  readonly deployedStatic = window.location.hostname.endsWith('github.io');
  values: Record<string, number | null> = {};
  loading = false;
  error = '';
  result: PredictionResponse | null = null;
  private api = inject(PredictionService);

  constructor() {
    for (const field of this.fields) this.values[field.name] = 0.0;
  }

  fillSample(mode: 'zero' | 'high-variance') {
    this.error = '';
    this.result = null;
    for (const field of this.fields) {
      if (mode === 'zero') {
        this.values[field.name] = 0.0;
      } else {
        // Generates realistic values across Santander feature ranges (-15 to +20)
        this.values[field.name] = Number((Math.random() * 35 - 15).toFixed(4));
      }
    }
  }

  submit() {
    this.error = '';
    this.result = null;
    if (this.deployedStatic) {
      this.error = 'Static deployment demo: run the Docker stack for live predictions.';
      return;
    }
    const payload: Record<string, number> = {};
    for (const field of this.fields) {
      const val = this.values[field.name];
      if (val === null || val === undefined || isNaN(Number(val))) {
        this.error = `Invalid numeric value for ${field.label}`;
        return;
      }
      payload[field.name] = Number(val);
    }
    this.loading = true;
    this.api.predict(payload).subscribe({
      next: res => { this.result = res; this.loading = false; },
      error: err => {
        this.error = `API Error ${err.status || ''}: ` + (err.error?.error || 'Failed to reach the PHP API');
        this.loading = false;
      }
    });
  }
}