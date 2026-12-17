import { DatePipe } from '@angular/common';
import { Component, computed, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { MOCK_ACCESS_HISTORY } from '../../data/mock-access-history';

@Component({
  selector: 'app-access-history',
  imports: [DatePipe, FormsModule],
  templateUrl: './access-history.html',
})
export class AccessHistory {
  protected readonly result = signal('');

  protected readonly records = computed(() =>
    MOCK_ACCESS_HISTORY.filter((r) => !this.result() || r.result === this.result()),
  );
}
