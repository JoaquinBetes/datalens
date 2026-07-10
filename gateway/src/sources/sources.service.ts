import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { Source } from '../entities/source.entity';
import { User } from '../entities/user.entity';
import { CreateSourceDto } from './dto/create-source.dto';

@Injectable()
export class SourcesService {
  constructor(
    @InjectRepository(Source)
    private readonly sourcesRepository: Repository<Source>,
  ) {}

  create(dto: CreateSourceDto, user: User): Promise<Source> {
    const source = this.sourcesRepository.create({
      name: dto.name,
      type: dto.type,
      connectionString: dto.connectionString,
      database: dto.database ?? null,
      user: { id: user.id } as User,
    });
    return this.sourcesRepository.save(source);
  }

  findAllForUser(user: User): Promise<Source[]> {
    return this.sourcesRepository.find({
      where: { user: { id: user.id } },
      order: { id: 'ASC' },
    });
  }
}