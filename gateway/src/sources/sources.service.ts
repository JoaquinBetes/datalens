import {
  BadGatewayException,
  Injectable,
  NotFoundException,
} from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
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
    private readonly config: ConfigService,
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

  async getContext(id: number, user: User) {
    const source = await this.sourcesRepository.findOne({
      where: { id, user: { id: user.id } },
    });
    if (!source) {
      throw new NotFoundException(`No existe la fuente ${id}`);
    }

    const baseUrl = this.config.get<string>('CONNECTORS_URL');
    let endpoint: string;
    let body: Record<string, unknown>;

    if (source.type === 'sql') {
      endpoint = `${baseUrl}/connectors/sql/context`;
      body = { connection_string: source.connectionString, sample_size: 3 };
    } else {
      endpoint = `${baseUrl}/connectors/mongo/context`;
      body = {
        connection_string: source.connectionString,
        database: source.database,
        sample_size: 20,
      };
    }

    const response = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });

    if (!response.ok) {
      const detail = await response.text();
      throw new BadGatewayException(`El conector fallo: ${detail}`);
    }

    return response.json();
  }
}
