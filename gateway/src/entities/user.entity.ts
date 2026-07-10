import {
  Column,
  CreateDateColumn,
  Entity,
  OneToMany,
  PrimaryGeneratedColumn,
} from 'typeorm';
import { Source } from './source.entity';

@Entity('users')
export class User {
  @PrimaryGeneratedColumn()
  id!: number;

  @Column()
  name!: string;

  @Column({ name: 'api_key', unique: true })
  apiKey!: string;

  @OneToMany(() => Source, (source) => source.user)
  sources!: Source[];

  @CreateDateColumn({ name: 'created_at' })
  createdAt!: Date;
}
