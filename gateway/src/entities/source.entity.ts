import {
  Column,
  CreateDateColumn,
  Entity,
  ManyToOne,
  PrimaryGeneratedColumn,
} from 'typeorm';
import { User } from './user.entity';

@Entity('sources')
export class Source {
  @PrimaryGeneratedColumn()
  id!: number;

  @Column()
  name!: string;

  @Column({ type: 'varchar' })
  type!: 'sql' | 'mongo';

  @Column({ name: 'connection_string' })
  connectionString!: string;

  @Column({ type: 'varchar', nullable: true })
  database!: string | null;

  @ManyToOne(() => User, (user) => user.sources)
  user!: User;

  @CreateDateColumn({ name: 'created_at' })
  createdAt!: Date;
}
