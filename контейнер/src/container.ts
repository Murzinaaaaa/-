export enum Lifetime {
  Singleton = 'singleton',
  Transient = 'transient',
  Scoped = 'scoped',
}

type Factory = (ctx: Container) => any;

interface Registration {
  factory: Factory;
  lifetime: Lifetime;
}

export class Container {
  private registrations = new Map<string, Registration>();
  private singletons = new Map<string, any>();
  private scoped = new Map<string, any>();
  private parent: Container | null;

  constructor(parent: Container | null = null) {
    this.parent = parent;
  }

  register(name: string, factory: Factory, lifetime: Lifetime = Lifetime.Transient) {
    this.registrations.set(name, { factory, lifetime });
  }

  resolve<T = any>(name: string): T {
    const reg = this.findRegistration(name);
    if (!reg) throw new Error(`Сервис "${name}" не зарегистрирован`);

    if (reg.lifetime === Lifetime.Singleton) {
      return this.getRoot().getSingleton(name, reg);
    }
    if (reg.lifetime === Lifetime.Scoped) {
      return this.getScoped(name, reg);
    }
    return reg.factory(this);
  }

  createScope(): Container {
    return new Container(this);
  }

  private findRegistration(name: string): Registration | null {
    if (this.registrations.has(name)) return this.registrations.get(name)!;
    return this.parent ? this.parent.findRegistration(name) : null;
  }

  private getRoot(): Container {
    let root: Container = this;
    while (root.parent) root = root.parent;
    return root;
  }

  private getSingleton(name: string, reg: Registration): any {
    if (!this.singletons.has(name)) {
      this.singletons.set(name, reg.factory(this));
    }
    return this.singletons.get(name);
  }

  private getScoped(name: string, reg: Registration): any {
    if (!this.scoped.has(name)) {
      this.scoped.set(name, reg.factory(this));
    }
    return this.scoped.get(name);
  }
}