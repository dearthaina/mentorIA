import { ComponentFixture, TestBed } from '@angular/core/testing';
import { HistoricoVazio } from './historico-vazio';

describe('HistoricoVazio', () => {
  let component: HistoricoVazio;
  let fixture: ComponentFixture<HistoricoVazio>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [HistoricoVazio],
    }).compileComponents();

    fixture = TestBed.createComponent(HistoricoVazio);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
